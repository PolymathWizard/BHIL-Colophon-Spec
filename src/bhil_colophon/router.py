"""Reference router: read a colophon, enforce the grant, dispatch or hold.

This is the component that makes end matter safe. The colophon is inert — it
proposes. The router, operating under human authorization, disposes. Three rules
govern every dispatch decision:

1. A ``route:`` value MUST be a member of the corresponding ``routes-*`` grant
   in the producing skill's front matter. Anything else is quarantined.
2. An item carrying ``requires_approval: true`` goes to the HITL queue, never
   direct to its destination.
3. A front-matter ``hitl-score`` of 4 or 5 forces approval on everything,
   regardless of what the run proposed. A skill cannot lower its own supervision
   level.

The dispatch table here is deliberately a plain dict of callables. Wiring it to
a real portal, metrics store, or Master Table is an integration concern, not a
spec concern.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from .parser import Colophon
from .validator import ROUTE_GRANTS, split_csv

Handler = Callable[[str, dict[str, Any]], None]

HITL_FLOOR = 4


@dataclass
class Decision:
    """What the router decided about one routed item."""

    kind: str
    route: str
    disposition: str  # dispatched | held | quarantined
    reason: str = ""
    item: dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:
        tail = f" \u2014 {self.reason}" if self.reason else ""
        return f"{self.disposition:12} {self.kind:12} -> {self.route}{tail}"


@dataclass
class RoutingResult:
    """Aggregate outcome of a routing pass."""

    decisions: list[Decision] = field(default_factory=list)

    @property
    def dispatched(self) -> list[Decision]:
        return [d for d in self.decisions if d.disposition == "dispatched"]

    @property
    def held(self) -> list[Decision]:
        return [d for d in self.decisions if d.disposition == "held"]

    @property
    def quarantined(self) -> list[Decision]:
        return [d for d in self.decisions if d.disposition == "quarantined"]

    def summary(self) -> str:
        return (
            f"{len(self.dispatched)} dispatched, "
            f"{len(self.held)} held for approval, "
            f"{len(self.quarantined)} quarantined"
        )


class Router:
    """Dispatches routed colophon items under a front-matter grant.

    Args:
        grants: The ``metadata`` mapping from the producing skill's front matter.
        handlers: Optional mapping of destination name to callable. A missing
            handler is not an error in dry-run mode; it is an error otherwise.
        dry_run: When True, nothing is invoked and every authorized item is
            reported as it would have been dispatched.
    """

    def __init__(
        self,
        grants: dict[str, Any],
        handlers: dict[str, Handler] | None = None,
        dry_run: bool = False,
    ) -> None:
        self.grants = grants or {}
        self.handlers = handlers or {}
        self.dry_run = dry_run
        self.hitl_floor = self._hitl_floor()
        self.quarantine: list[tuple[str, dict[str, Any], str]] = []
        self.hitl_queue: list[tuple[str, dict[str, Any]]] = []
        self._seen_keys: set[str] = set()

    def _hitl_floor(self) -> bool:
        try:
            return int(self.grants.get("hitl-score", 0)) >= HITL_FLOOR
        except (TypeError, ValueError):
            # An unreadable supervision score fails closed.
            return True

    def allowed_routes(self, kind: str) -> list[str]:
        """Destinations the grant authorizes for a payload kind."""
        return split_csv(self.grants.get(ROUTE_GRANTS[kind], ""))

    def route(self, colophon: Colophon) -> RoutingResult:
        """Process every routed item in a colophon region.

        Args:
            colophon: A parsed region.

        Returns:
            A :class:`RoutingResult` recording one decision per item.
        """
        result = RoutingResult()

        for _block_index, kind, item in colophon.routed_items():
            route = str(item.get("route", ""))
            allowed = self.allowed_routes(kind)

            if not route:
                self.quarantine.append((kind, item, "no route declared"))
                result.decisions.append(
                    Decision(kind, "(none)", "quarantined", "no route declared", item)
                )
                continue

            if route not in allowed:
                reason = f"ungranted route; {ROUTE_GRANTS[kind]} = {allowed or '(empty)'}"
                self.quarantine.append((kind, item, reason))
                result.decisions.append(Decision(kind, route, "quarantined", reason, item))
                continue

            # Idempotency: a repeated run must not re-enqueue work already queued.
            key = item.get("idempotency_key")
            if key and str(key) in self._seen_keys:
                result.decisions.append(
                    Decision(
                        kind, route, "held", f"duplicate idempotency_key {key}; suppressed", item
                    )
                )
                continue
            if key:
                self._seen_keys.add(str(key))

            if self.hitl_floor or item.get("requires_approval") is True:
                reason = "hitl-score floor" if self.hitl_floor else "requires_approval: true"
                self.hitl_queue.append((route, item))
                result.decisions.append(Decision(kind, route, "held", reason, item))
                continue

            if self.dry_run:
                result.decisions.append(Decision(kind, route, "dispatched", "dry run", item))
                continue

            handler = self.handlers.get(route)
            if handler is None:
                reason = f"no handler registered for `{route}`"
                self.quarantine.append((kind, item, reason))
                result.decisions.append(Decision(kind, route, "quarantined", reason, item))
                continue

            handler(kind, item)
            result.decisions.append(Decision(kind, route, "dispatched", "", item))

        return result

    def approve(self, index: int) -> tuple[str, dict[str, Any]]:
        """Release one held item from the HITL queue.

        In a full deployment, approval also appends an ``event: dispatched``
        block to the artifact, which is itself chained. The colophon is
        therefore both the request and, once approved, the receipt: there is no
        separate approval log to reconcile.

        Args:
            index: Position in :attr:`hitl_queue`.

        Returns:
            The ``(route, item)`` pair that was released.
        """
        route, item = self.hitl_queue.pop(index)
        if not self.dry_run:
            handler = self.handlers.get(route)
            if handler is not None:
                handler("approved", item)
        return route, item


def dispatch_event_block(run_id: str, prior_digest: str, routes: list[str], approver: str) -> str:
    """Render the ``event: dispatched`` block appended after approval.

    Args:
        run_id: The originating run identifier.
        prior_digest: Digest of bytes ``[0, S_n)`` for this new block, from
            :func:`bhil_colophon.chain.seal_next`.
        routes: Destinations that were actually dispatched.
        approver: Who authorized the dispatch.

    Returns:
        A ready-to-append colophon block, delimiter included.
    """
    dests = ", ".join(routes)
    return (
        "\n...\n"
        "event: dispatched\n"
        f"run: {run_id}\n"
        f"prior: {prior_digest}\n"
        f"approved_by: {approver}\n"
        f'dispatched_to: "{dests}"\n'
    )
