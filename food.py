from uuid import uuid4
from random import choices, randint

ingredients = ["💧", "🌾", "🍎", "🍖", "🍄", "🍋", "🍇", "🍉", "🍊", "🍌"]
ingredient_probabilities = [1.0] * len(ingredients)
nutrition_values = {
    "💧": 3,
    "🌾": 1,
    "🍎": 6,
    "🍖": 10,
    "🍄": 4,
    "🍋": 2,
    "🍇": 5,
    "🍉": 7,
    "🍊": 3,
    "🍌": 4,
}
food_quality = {"burnt": -1.15, "rotten": -1, "fresh": 1, "delicious": 1.15, "gourmet": 2}


class Food:
    def __init__(self, **kwargs):

        self.uuid: str = uuid4().hex
        self.name: str = ""
        self.chef: str = kwargs['chef']
        self.year: int = kwargs['year']
        self.chef_preference: list[float] = [a+b for a,b in zip(kwargs['chef_preference'], ingredient_probabilities)]
        self.recipe: list[str] = choices(ingredients, self.chef_preference, k=randint(2, 8))
        self.quality: str = choices(list(food_quality.keys()), weights=[5, 10, 50, 25, 3])[0]
        self.nutrition: int = round(
            sum(nutrition_values[ingredient] for ingredient in self.recipe)
            * food_quality[self.quality]
            * kwargs['chef_skill']
        )
        if "🍖" in self.recipe:
            self.name += " Meat"
        elif any(
            ingredient in self.recipe
            for ingredient in ["🍎", "🍌", "🍊", "🍋", "🍇", "🍉"]
        ):
            self.name += " Fruit"
        elif "🍄" in self.recipe:
            self.name += " Mushroom"
        if "🌾" in self.recipe:
            self.name += " Porridge"
        elif "💧" in self.recipe:
            self.name += " Soup"
        if self.name == " Meat":
            self.name = " Steak"
        self.name = self.quality.capitalize() +  self.name
        self.name = self.name.strip()
