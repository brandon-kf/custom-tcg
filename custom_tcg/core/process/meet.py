"""Rest to remove exertion from all owned beings in play."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast, override

from custom_tcg.core.action import Action
from custom_tcg.core.card.select_by_choice import SelectByChoice
from custom_tcg.core.dimension import ActionStateDef, CardTypeDef
from custom_tcg.core.effect.activated import Activated
from custom_tcg.core.execution.activate import Activate
from custom_tcg.core.execution.execution import Resolve
from custom_tcg.core.execution.play import Play

if TYPE_CHECKING:
    from collections.abc import Callable

    from custom_tcg.core.interface import (
        IAction,
        ICard,
        IExecutionContext,
        IPlayer,
    )


class Meet(Action):
    """Decide whether to act or pass."""

    act: str = "Act: Choose a played, untapped Activity to activate."
    pass_time: str = (
        "Pass time: Play this card untapped in the next player's play area."  # noqa: S105
    )
    act_or_pass: SelectByChoice

    def __init__(
        self: Meet,
        card: ICard,
        player: IPlayer,
        selectors: list[IAction] | None = None,
        costs: list[IAction] | None = None,
        bind: Callable[[IAction, ICard, IPlayer], bool] | None = None,
    ) -> None:
        """Create a meet action."""
        super().__init__(
            name="Meet",
            card=card,
            player=player,
            selectors=selectors,
            costs=costs,
            bind=bind,
        )

        self.act_or_pass = SelectByChoice(
            name="Act or pass time?",
            options=[self.act, self.pass_time],
            accept_n=1,
            require_n=True,
            card=self.card,
            player=self.player,
        )

        self.selectors.append(self.act_or_pass)

    @override
    def enter(self: Meet, context: IExecutionContext) -> None:
        """Choose an activity or pass time."""
        super().enter(context=context)

        next_actions: list[IAction]

        if self.act_or_pass.selected[0] == self.act:
            select_activity = SelectByChoice(
                name="Select an activity.",
                options=lambda context: [
                    next(
                        action
                        for action in card.actions
                        if isinstance(action, Activate)
                    )
                    for card in context.player.played
                    if CardTypeDef.process in card.types
                    and next(
                        (
                            effect
                            for effect in card.effects
                            if isinstance(effect, Activated)
                        ),
                        None,
                    )
                    is None
                ],
                accept_n=1,
                require_n=False,
                card=self.card,
                player=self.player,
            )

            next_actions = [
                Resolve(
                    action=cast("IAction", select_activity.selected[0]),
                    card=self.card,
                    player=self.player,
                    selectors=[select_activity],
                ),
            ]

        elif self.act_or_pass.selected[0] == self.pass_time:
            next_actions = [
                Play(
                    card=self.card,
                    player=self.player,
                ),
            ]

        for action in next_actions:
            action.state = ActionStateDef.queued
            context.ready.append(action)
