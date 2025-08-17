import os
import sys

# Add the parent directory to the Python path to allow for package-based imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.models import initialize_database, Category, MenuItem, db


def setup_database():
    """
    Initializes the database and populates it with sample data.
    """
    print("Initializing the database...")
    initialize_database()
    print("Database initialized.")

    print("Populating with sample data...")
    db.connect()

    # Check if there is already data
    if Category.select().count() == 0 and MenuItem.select().count() == 0:
        # Create sample categories
        drinks = Category.create(name="نوشیدنی‌ها")
        main_courses = Category.create(name="غذاهای اصلی")
        desserts = Category.create(name="دسرها")

        # Create sample menu items
        MenuItem.create(
            name="قهوه لاته",
            description="اسپرسو با شیر بخار داده شده",
            price=55000,
            image_filename="latte.jpg",
            category=drinks,
        )
        MenuItem.create(
            name="چای سیاه",
            description="چای دم‌کرده ایرانی",
            price=30000,
            image_filename="black-tea.jpg",
            category=drinks,
        )
        MenuItem.create(
            name="پاستا آلفردو",
            description="پاستا پنه با سس آلفردو و مرغ گریل شده",
            price=180000,
            image_filename="alfredo.jpg",
            category=main_courses,
        )
        MenuItem.create(
            name="کیک شکلاتی",
            description="کیک شکلاتی غنی با گاناش",
            price=95000,
            image_filename="chocolate-cake.jpg",
            category=desserts,
        )
        print("Sample data has been added.")
    else:
        print("Database already contains data. Skipping sample data population.")

    db.close()
    print("Setup complete.")


if __name__ == "__main__":
    setup_database()
