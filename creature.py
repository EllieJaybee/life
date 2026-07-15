from dataclasses import dataclass, field
import logging
from random import choice, choices, randint, shuffle
from statistics import mode

from food import Food, ingredients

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
    skills: dict[str, dict] = field(init=False)
    activity_dict: dict[str, callable] = field(init=False)
    cooked_food: list[str] = field(default_factory=list)
    food_ate: list[str] = field(default_factory=list)
    ingredient_preference: dict[str, float] = field(
        default_factory=lambda: {ingredient: 0.0 for ingredient in ingredients}
    )
    activity_affinity: dict[str, float] = field(init=False)

    def __post_init__(self):

        self.activity_dict = {
            "eating": self.eat,
            "sleeping": self.sleep,
            "attacking": self.attack,
            "reproducing": self.reproduce,
            "talking": self.talk_to,
            "cooking": self.cook,
        }
        self.skills = {
            "combat": 1.0,
            "cooking": 1.0,
            "charisma": 1.0,
        }
        self.activity_affinity = {
            "eating": 1.0,
            "sleeping": 1.0,
            "attacking": 0.0,
            "reproducing": 0.0,
            "talking": 0.0,
            "cooking": 0.0,
        }

    def age_up(self):

        self.age += 1
        if self.age == 3:
            self.favorite_activities.extend(["talking"] * 3)
            self.activity_affinity["talking"] += 1.0
            logger.info(f"{self.name} has learned to talk.")
        elif self.age == 10:
            self.favorite_activities.extend(["cooking"] * 3)
            self.activity_affinity["cooking"] += 1.0
            logger.info(f"{self.name} has learned to cook.")
        elif self.age == 18:
            self.favorite_activities.extend(["reproducing"] * 3)
            self.activity_affinity["reproducing"] += 1.0
            logger.info(f"{self.name} has reached reproductive age.")
        elif self.age == 20:
            self.favorite_activities.extend(["attacking"] * 11)
            self.activity_affinity["attacking"] += 1.0
            logger.info(f"{self.name} has learnt combat skills.")
        self.hurt(1, log=False)
        logger.info(f"{self.name} is now {self.age} years old and has {self.health} health.")

    def attack(self, **kwargs):

        if kwargs.get("target"):
            target = kwargs["target"]
            is_origin: bool = False
        else:
            targets: list[str] = kwargs["current_alive_creatures"].copy()
            targets.remove(self.name)
            if not targets:
                logger.info(f"{self.name} wants to attack but there are no targets.")
                return self.do(**kwargs)
            if self.hate_list:
                targets.extend(self.hate_list)
            target: "Creature" = kwargs["creature_dict"][choice(targets)]
            is_origin: bool = True
        logger.info(f"{self.name} attacks {target.name}.")
        target.hurt(round(1 * self.skills["combat"]))
        if is_origin:
            target.attack(target=self, **kwargs)
        target.hate_list.append(self.name)
        self.skills["combat"] += 0.25
        self.favorite_activities.append("attacking")
        self.activity_affinity["attacking"] += 1.0

    def cook(self, **kwargs):

        food = Food(
            chef=self.name,
            year=kwargs["year"],
            chef_skill=self.skills["cooking"],
            chef_preference=list(self.ingredient_preference.values()),
        )
        kwargs["food_dict"][food.uuid] = food
        self.cooked_food.append({"name": food.name, "recipe": "".join(food.recipe)})
        self.skills["cooking"] += 0.25
        self.favorite_activities.append("cooking")
        self.activity_affinity["cooking"] += 1.0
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
        self.food_ate.append({"name": food.name, "recipe": "".join(food.recipe)})
        for ingredient in food.recipe:
            self.ingredient_preference[ingredient] += 1
        self.favorite_activities.append("eating")
        self.activity_affinity["eating"] += 1.0

    def heal(self, amount: int = 1, log: bool = True):

        self.modify_health(amount, log=log)

    def hurt(self, damage: int = 1, log: bool = True):

        self.modify_health(-damage, log=log)

    def influence(self, **kwargs):

        data: list = kwargs["data"]
        other_data: list = kwargs["other_data"]
        amount_copied: int = kwargs["amount_copied"]
        copied_data = data.copy()
        shuffle(copied_data)
        for i in range(amount_copied):
            if copied_data:
                other_data.append(copied_data.pop())

    def list_cleanup(self, **kwargs):

        list_to_clean: list[str] = kwargs["list_to_clean"]
        reference_list: list[str] = kwargs["reference_list"]
        for item in list_to_clean.copy():
            if item not in reference_list:
                list_to_clean.remove(item)

    def modify_health(self, amount: int, log: bool = True):

        self.health += amount
        if self.health < 0:
            self.health = 0
        if log:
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
        self.influence( data=self.like_list, other_data=child.like_list, amount_copied=randint(5, 10))
        self.influence(data=self.hate_list, other_data=child.hate_list, amount_copied=randint(5, 10))
        base_activities = ["eating", "sleeping"]
        self.influence(data=self.favorite_activities, other_data=child.favorite_activities, amount_copied=randint(1, 3))
        child.list_cleanup(
            reference_list=base_activities, list_to_clean=child.favorite_activities
        )
        child.parent = self.name
        self.children.append(child.name)
        current_alive_creatures.append(child.name)
        self.health = round(self.health * 0.66)
        self.favorite_activities.append("reproducing")
        self.activity_affinity["reproducing"] += 1.0
        logger.info(
            f"{self.name} reproduces. A new creature named {child.name} is born."
        )

    def sleep(self, **_):

        self.favorite_activities.append("sleeping")
        logger.info(f"{self.name} sleeps.")

    def talk_to(self, **kwargs):

        if kwargs.get("target"):
            target = kwargs["target"]
            is_origin: bool = False
        else:
            targets: list[str] = kwargs["current_alive_creatures"].copy()
            targets.remove(self.name)
            if not targets:
                logger.info(f"{self.name} wants to talk but there are no other creatures.")
                return self.do(**kwargs)
            targets.extend(self.like_list)
            target: "Creature" = kwargs["creature_dict"][choice(targets)]
            is_origin: bool = True
        target.like_list.extend([self.name] * round(self.skills["charisma"]))
        self.skills["charisma"] += 0.25
        logger.info(f"{self.name} talks to {target.name}.")
        if is_origin:
            target.talk_to(target=self, **kwargs)
        self.favorite_activities.append("talking")
        self.activity_affinity["talking"] += 1.0

    def to_dict(self):

        return {
            "name": self.name,
            "health": self.health,
            "original_health": self.original_health,
            "age": self.age,
            "most_hated": mode(self.hate_list) if self.hate_list else None,
            "most_liked": mode(self.like_list) if self.like_list else None,
            "skills": self.skills,
            "favorite_activity": mode(self.favorite_activities)
            if self.favorite_activities[3:]
            else None,
            "parent": self.parent,
            "children": self.children,
            "cooked_food": self.cooked_food,
            "food_ate": self.food_ate,
            "ingredient_preference": self.ingredient_preference
            if any(list(self.ingredient_preference.values()))
            else None,
        }

    def __str__(self):

        return self.name
