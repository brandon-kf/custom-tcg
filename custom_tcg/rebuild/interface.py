"""Provide key interfaces for structural abstraction, to be subclassed."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from custom_tcg.core.dimension import (
        ActionState,
        CardClass,
        CardType,
        EffectState,
    )


logger: logging.Logger = logging.getLogger(name=__name__)


class INamed:
    """Allow many types of objects to be identifiable by name."""

    name: str


class ISessionTracked:
    """Allow many types of objects to be identifiable within a session."""

    session_object_id: str


class IPlayer(INamed, ISessionTracked):
    """A tcg match player."""

    decks: list[IDeck]
    starting_cards: list[ICard]
    main_cards: list[ICard]
    processes: list[ICard]
    hand: list[ICard]
    played: list[ICard]
    discard: list[ICard]

    def select_deck(self: IPlayer, deck: IDeck) -> None:
        """Select a deck for play."""
        self.starting_cards = deck.starting
        self.main_cards = deck.main


class IDeck(INamed):
    """A deck of cards."""

    player: IPlayer
    starting: list[ICard]
    main: list[ICard]


class ICard(INamed, ISessionTracked):
    """A tcg card."""

    player: IPlayer
    types: list[CardType]
    classes: list[CardClass]
    actions: list[IAction]
    effects: list[IEffect]
    action_registry: list[IAction]

    @classmethod
    def create(cls: type[ICard], player: IPlayer) -> ICard:
        """Create an instance of this card."""
        raise NotImplementedError

    def register(self: ICard, action: IAction) -> ICard:
        """Allow actions to be tracked for binding."""
        raise NotImplementedError

    def map_binding_operation(
        self: ICard,
        context: IExecutionContext,
        operation: Callable[[IAction, IAction], None],
    ) -> None:
        """Apply a operation to all potential bindings with this card."""
        raise NotImplementedError

    def add_binding(self: ICard, existing: IAction, entering: IAction) -> None:
        """Subscribe one action to another."""
        raise NotImplementedError

    def add_bindings(self: ICard, context: IExecutionContext) -> None:
        """Subscribe all known actions to each other."""
        raise NotImplementedError

    def remove_binding(
        self: ICard,
        existing: IAction,
        exiting: IAction,
    ) -> None:
        """Unsubscribe one action from another."""
        raise NotImplementedError

    def remove_bindings(self: ICard, context: IExecutionContext) -> None:
        """Unsubscribe all known actions from each other."""
        raise NotImplementedError


class IAction(INamed, ISessionTracked):
    """An action to be executed in a match."""

    card: ICard
    player: IPlayer
    state: ActionState
    selectors: list[IAction]
    costs: list[IAction]
    bind: Callable[[IAction, ICard, IPlayer], bool] | None
    notify: list[IAction]


class IEffect(INamed, ISessionTracked):
    """An effect applied to a card."""

    state: EffectState
    actions: list[IAction]
    card_affected: ICard
    card_affecting: ICard
    card_originating: ICard


class IExecutionContext:
    """Match context for an action."""

    player: IPlayer
    process: ICard
    ready: list[IAction]
    choices: list[IAction]
    players: list[IPlayer]
