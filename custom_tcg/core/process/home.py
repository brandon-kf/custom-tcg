"""Create Let's Rest instances."""

from __future__ import annotations

from typing import TYPE_CHECKING

from custom_tcg.core.card.card import Card
from custom_tcg.core.dimension import CardClassDef, CardTypeDef
from custom_tcg.core.effect.effect import Effect
from custom_tcg.core.execution.activate import Activate
from custom_tcg.core.execution.play import Play
from custom_tcg.core.process.meet import Meet

if TYPE_CHECKING:
    from custom_tcg.core.interface import IPlayer


class Home(Card):
    """Create Let's Play instances."""

    name: str = "Let's Rest"

    @classmethod
    def create(cls: type[Home], player: IPlayer) -> Home:
        """Create a Let's Rest instance."""
        home = Home(
            name=cls.name,
            player=player,
            types=[CardTypeDef.process],
            classes=[CardClassDef.rest],
        )

        home.actions.extend(
            (
                Play(card=home, player=player),
                Activate(
                    actions=[Meet(card=home, player=player)],
                    card=home,
                    player=player,
                ),
            ),
        )

        home.effects.append(
            Effect(name="Base Stats", card=home),
        )

        return home
