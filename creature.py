from dataclasses import dataclass, field
import logging
from random import choice, choices, randint, shuffle
from statistics import mode

from food import Food

logger = logging.getLogger(__name__)


morphemes = [
    "A'",
    "BA",
    "BI",
    "BO",
    "BU",
    "BE",
    "DA",
    "DI",
    "DU",
    "DE",
    "DO",
    "E'",
    "FA",
    "FI",
    "FU",
    "GA",
    "GE",
    "GI",
    "GU",
    "GO",
    "KA",
    "KE",
    "KI",
    "KO",
    "KU",
    "LA",
    "LE",
    "LI",
    "LO",
    "LU",
    "MA",
    "ME",
    "MI",
    "MO",
    "MU",
    "NA",
    "NE",
    "NI",
    "NO",
    "NU",
    "O'",
    "PA",
    "PE",
    "PI",
    "PO",
    "PU",
    "RA",
    "RE",
    "RI",
    "RO",
    "RU",
    "SA",
    "SE",
    "SI",
    "SO",
    "SU",
    "TA",
    "TE",
    "TI",
    "TO",
    "TU",
    "YA",
    "YE",
    "YU",
    "YO",
    "YI",
    "ZA",
    "ZE",
    "ZI",
    "ZO",
    "ZU",
]


@dataclass
class Creature:
    name: str
    original_health: int = 50
    health: int = original_health
    age: int = 0
    parent: str | None = None
    children: list[str] = field(default_factory=list)
    hate_list: list[str] = field(default_factory=list)
    like_list: list[str] = field(default_factory=list)
    favorite_activities: list[str] = field(
        default_factory=lambda: ["eating", "sleeping"]
    )
    activity_dict: dict[str, callable] = field(init=False)
    cooked_food: list[str] = field(default_factory=list)
    food_ate: list[str] = field(default_factory=list)

    def __post_init__(self):

        self.activity_dict = {
            "eating": self.eat,
            "sleeping": self.sleep,
            "attacking": self.attack,
            "reproducing": self.reproduce,
            "talking": self.talk_to,
            "cooking": self.cook,
        }

    def age_up(self):

        self.age += 1
        if self.age == 3:
            self.favorite_activities.extend(["talking"] * 3)
            logger.info(f"{self.name} has learned to talk.")
        elif self.age == 10:
            self.favorite_activities.extend(["cooking"] * 3)
            logger.info(f"{self.name} has learned to cook.")
        elif self.age == 18:
            self.favorite_activities.extend(["reproducing"] * 3)
            logger.info(f"{self.name} has reached reproductive age.")
        elif self.age == 20:
            self.favorite_activities.extend(["attacking"] * 11)
            logger.info(f"{self.name} has learnt combat skills.")
        logger.info(f"{self.name} is now {self.age} years old.")
        self.hurt(1)

    def attack(self, **kwargs):

        targets: list[str] = kwargs["current_alive_creatures"].copy()
        targets.remove(self.name)
        if not targets:
            logger.info(f"{self.name} wants to attack but there are no targets.")
            return self.do(**kwargs)
        if self.hate_list:
            targets.extend(self.hate_list)
        target: "Creature" = kwargs["creature_dict"][choice(targets)]
        logger.info(f"{self.name} attacks {target.name}.")
        target.hurt(10)
        self.hurt(1)
        target.hate_list.append(self.name)
        self.favorite_activities.append("attacking")

    def cook(self, **kwargs):

        food = Food(chef=self.name, year=kwargs["year"])
        kwargs["food_dict"][food.uuid] = food
        self.cooked_food.append(food.name)
        self.favorite_activities.append("cooking")
        logger.info(f"{self.name} cooks some {food.name}.")

    def do(self, **kwargs):

        self.list_cleanup(
            reference_list=kwargs["current_alive_creatures"],
            list_to_clean=self.like_list,
        )
        self.list_cleanup(
            reference_list=kwargs["current_alive_creatures"],
            list_to_clean=self.hate_list,
        )
        activity = choice(self.favorite_activities)
        self.activity_dict[activity](
            current_alive_creatures=kwargs["current_alive_creatures"],
            creature_dict=kwargs["creature_dict"],
            food_dict=kwargs["food_dict"],
            year=kwargs["year"],
        )

    def eat(self, **kwargs):

        food_dict: dict[str, Food] = kwargs["food_dict"]
        if not food_dict:
            logger.info(f"{self.name} wants to eat but there is no food.")
            return self.do(**kwargs)
        food = food_dict.pop(choice(list(food_dict.keys())))
        logger.info(
            f"{self.name} eats {food.name} made by {food.chef} in year {food.year}."
        )
        self.heal(food.nutrition)
        self.food_ate.append(food.name)
        self.favorite_activities.append("eating")

    def heal(self, amount: int = 1):

        self.modify_health(amount)

    def hurt(self, damage: int = 1):

        self.modify_health(-damage)

    def influence(self, data: list, other_data: list):

        copied_data = data.copy()
        shuffle(copied_data)
        for i in range(randint(5, 10)):
            if copied_data:
                other_data.append(copied_data.pop())

    def list_cleanup(self, **kwargs):

        list_to_clean: list[str] = kwargs["list_to_clean"]
        reference_list: list[str] = kwargs["reference_list"]
        for item in list_to_clean.copy():
            if item not in reference_list:
                list_to_clean.remove(item)

    def modify_health(self, amount: int):

        self.health += amount
        if self.health < 0:
            self.health = 0
        logger.info(
            f"{self.name} {'heals' if amount > 0 else 'takes'} {abs(amount)} {'health' if amount > 0 else 'damage'} and now has {self.health} health."
        )

    def reproduce(self, **kwargs):

        creature_dict: dict[str, "Creature"] = kwargs["creature_dict"]
        current_alive_creatures: list[str] = kwargs["current_alive_creatures"]
        name = "".join(choices(morphemes, k=choice(range(2, 5)))).capitalize()
        child = Creature(
            name,
            self.original_health + (randint(-5, 5)),
        )
        creature_dict[child.name] = child
        self.influence(self.like_list, child.like_list)
        self.influence(self.hate_list, child.hate_list)
        base_activities = ["eating", "sleeping"]
        self.influence(self.favorite_activities, child.favorite_activities)
        child.list_cleanup(
            reference_list=base_activities, list_to_clean=child.favorite_activities
        )
        child.parent = self.name
        self.children.append(child.name)
        current_alive_creatures.append(child.name)
        self.health = round(self.health * 0.66)
        self.favorite_activities.append("reproducing")
        logger.info(
            f"{self.name} reproduces. A new creature named {child.name} is born."
        )

    def sleep(self, **_):

        self.favorite_activities.append("sleeping")
        logger.info(f"{self.name} sleeps.")

    def talk_to(self, **kwargs):

        targets: list[str] = kwargs["current_alive_creatures"].copy()
        targets.remove(self.name)
        if not targets:
            logger.info(f"{self.name} wants to talk but there are no other creatures.")
            return self.do(**kwargs)
        targets.extend(self.like_list)
        target: "Creature" = kwargs["creature_dict"][choice(targets)]
        self.like_list.append(target.name)
        target.like_list.append(self.name)
        logger.info(f"{self.name} talks to {target.name}.")

    def to_dict(self):

        return {
            "name": self.name,
            "health": self.health,
            "age": self.age,
            "most_hated": mode(self.hate_list) if self.hate_list else None,
            "most_liked": mode(self.like_list) if self.like_list else None,
            "favorite_activity": mode(self.favorite_activities)
            if self.favorite_activities[3:]
            else None,
            "parent": self.parent,
            "children": self.children,
            "cooked_food": self.cooked_food,
            "food_ate": self.food_ate,
        }

    def __str__(self):

        return self.name
