import os
from peewee import (
    SqliteDatabase,
    Model,
    CharField,
    TextField,
    FloatField,
    ForeignKeyField,
    BooleanField,
)

# Define the database file path
db_path = os.path.join(os.path.dirname(__file__), "..", "database", "menu.db")
os.makedirs(os.path.dirname(db_path), exist_ok=True)

# Create a Peewee database instance
db = SqliteDatabase(db_path)


class BaseModel(Model):
    class Meta:
        database = db


class Category(BaseModel):
    """Represents a category of menu items, e.g., 'Drinks', 'Main Dishes'."""

    name = CharField(unique=True, help_text="The name of the category (e.g., نوشیدنی‌ها)")

    def to_dict(self):
        return {"id": self.id, "name": self.name}


class MenuItem(BaseModel):
    """Represents a single item on the menu."""

    name = CharField(help_text="The Persian name of the menu item")
    description = TextField(help_text="A short description of the item")
    price = FloatField(help_text="The price of the item")
    image_filename = CharField(
        help_text="The filename of the uploaded image for the item"
    )
    category = ForeignKeyField(
        Category, backref="items", help_text="The category this item belongs to"
    )
    is_visible = BooleanField(
        default=True, help_text="Whether the item is visible to customers"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "image_url": f"/static/uploads/{self.image_filename}",
            "category_id": self.category.id,
            "is_visible": self.is_visible,
        }


def initialize_database():
    """Create the database and tables if they don't exist."""
    db.connect()
    db.create_tables([Category, MenuItem], safe=True)
    db.close()
