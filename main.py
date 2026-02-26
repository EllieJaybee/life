from random import randint, choices
from json import dumps
import logging

from config import YEARS_TO_SIMULATE, INITIAL_CREATURES_AMT
from creature import Creature, morphemes

creature_dict: dict[str, Creature] = {}
alive_creatures: list[Creature] = []

logger = logging.getLogger(__name__)


def main():

    logging.basicConfig(
        filename="life.log", filemode="w", format="%(message)s", level=logging.INFO
    )
    logger.info("Simulation started.")

    for i in range(INITIAL_CREATURES_AMT):
        name = "".join(choices(morphemes, k=randint(2, 5))).capitalize()
        creature = Creature(name)
        creature_dict[creature.name] = creature

    alive_creatures = list(creature_dict.keys())

    for i in range(YEARS_TO_SIMULATE):
        logger.info(f"Year {i + 1}:")
        logger.info("===============")
        current_alive_creatures = alive_creatures.copy()
        for creature_name in alive_creatures:
            creature: Creature = creature_dict[creature_name]
            creature.do(
                current_alive_creatures=current_alive_creatures,
                creature_dict=creature_dict,
            )
            if creature.health > 0:
                creature.age_up()
            if creature.health <= 0:
                for name in alive_creatures:
                    logger.debug(f"Alive: {name}")
                current_alive_creatures.remove(creature.name)
                logger.info(f"{creature.name} has died.")
            logger.info(" ")
        alive_creatures = current_alive_creatures
    for creature in creature_dict.values():
        logger.info(f"{dumps(creature.to_dict(), indent=2)}")
    logger.info("Simulation ended.")


if __name__ == "__main__":
    main()
