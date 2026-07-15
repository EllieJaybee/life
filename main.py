from random import randint, choices
from json import dumps
import logging

from config import YEARS_TO_SIMULATE, INITIAL_CREATURES_AMT
from creature import Creature, morphemes
from food import Food

creature_dict: dict[str, Creature] = {}
alive_creatures: list[Creature] = []
food_dict: dict[str, Food] = {}


def main():

    logger = logging.getLogger(__name__)
    logging.basicConfig(
        filename="life.log", filemode="w", level=logging.INFO, format="%(message)s", encoding="utf-8"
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
                food_dict=food_dict,
                year=i + 1,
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
        logger.info(f"{dumps(creature.to_dict(), indent=2, ensure_ascii=False)}")
    logger.info(
        f"There are {len(alive_creatures)} creatures alive at the end of the simulation."
    )
    logger.info(
        f"There were {len(creature_dict)} creatures in total during the simulation."
    )
    logger.info(
        f"There are {len(food_dict)} food items left at the end of the simulation."
    )
    logger.info("Simulation ended.")


if __name__ == "__main__":
    main()
