import os
from flask import Flask, jsonify, render_template, request, redirect, url_for, session, flash
from functools import wraps
import qrcode
import io
import base64
from werkzeug.utils import secure_filename
from .models import db, Category, MenuItem

# --- App Configuration ---
app = Flask(__name__)
app.config["SECRET_KEY"] = "your_super_secret_key"  # Change this in production
app.config["UPLOAD_FOLDER"] = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "static", "uploads"
)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

# --- Database Hooks ---
@app.before_request
def before_request():
    """Connect to the database before each request."""
    db.connect()


@app.after_request
def after_request(response):
    """Close the database connection after each request."""
    db.close()
    return response


# --- API Endpoints (for frontend to fetch data) ---
@app.route("/api/categories")
def get_categories():
    """API endpoint to get all categories."""
    categories = [category.to_dict() for category in Category.select()]
    return jsonify(categories)


@app.route("/api/menu-items")
def get_menu_items():
    """API endpoint to get all visible menu items."""
    menu_items = [
        item.to_dict()
        for item in MenuItem.select().where(MenuItem.is_visible == True)
    ]
    return jsonify(menu_items)


# --- Customer Facing Route ---
@app.route("/")
def menu():
    """Displays the customer-facing menu page."""
    # This will be an HTML page that uses JavaScript to fetch from the APIs
    return render_template("index.html")


# --- Admin Authentication ---
ADMIN_PASSWORD = "admin"  # Simple hardcoded password

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "logged_in" not in session:
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated_function

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["logged_in"] = True
            return redirect(url_for("admin_dashboard"))
        else:
            flash("رمز عبور اشتباه است")
            return redirect(url_for("admin_login"))
    return render_template("login.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop("logged_in", None)
    return redirect(url_for("menu"))


# --- Admin Panel Routes ---
@app.route("/admin")
@login_required
def admin_dashboard():
    return render_template("admin.html") # A simple dashboard page for now

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/admin/items")
@login_required
def admin_manage_items():
    """Page to list all menu items."""
    items = MenuItem.select().order_by(MenuItem.category)
    return render_template("manage_items.html", items=items)

@app.route("/admin/items/add", methods=["GET", "POST"])
@login_required
def admin_add_item():
    """Page to add a new menu item."""
    if request.method == "POST":
        # --- Form data ---
        name = request.form.get("name")
        description = request.form.get("description")
        price = request.form.get("price")
        category_id = request.form.get("category_id")

        # --- File handling ---
        if 'image' not in request.files:
            flash('No file part', 'error')
            return redirect(request.url)
        file = request.files['image']
        if file.filename == '':
            flash('No selected file', 'error')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

            # --- Database record creation ---
            MenuItem.create(
                name=name,
                description=description,
                price=float(price),
                category=category_id,
                image_filename=filename
            )
            flash("آیتم با موفقیت اضافه شد.", "success")
            return redirect(url_for("admin_manage_items"))
        else:
            flash("فرمت فایل تصویر مجاز نیست.", "error")

    # --- For GET request ---
    categories = Category.select()
    return render_template("add_item.html", categories=categories, submit_button_text="افزودن آیتم")

@app.route("/admin/items/edit/<int:item_id>", methods=["GET", "POST"])
@login_required
def admin_edit_item(item_id):
    """Page to edit an existing menu item."""
    try:
        item = MenuItem.get_by_id(item_id)
    except MenuItem.DoesNotExist:
        flash("آیتم یافت نشد.", "error")
        return redirect(url_for("admin_manage_items"))

    if request.method == "POST":
        item.name = request.form.get("name")
        item.description = request.form.get("description")
        item.price = float(request.form.get("price"))
        item.category = request.form.get("category_id")

        file = request.files.get('image')
        if file and file.filename != '' and allowed_file(file.filename):
            # Delete old image if it exists? Optional. For now, just overwrite.
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            item.image_filename = filename

        item.save()
        flash("آیتم با موفقیت ویرایش شد.", "success")
        return redirect(url_for("admin_manage_items"))

    # --- For GET request ---
    categories = Category.select()
    return render_template("edit_item.html", item=item, categories=categories, submit_button_text="ذخیره تغییرات")

@app.route("/admin/items/delete/<int:item_id>")
@login_required
def admin_delete_item(item_id):
    """Handles deletion of a menu item."""
    try:
        item = MenuItem.get_by_id(item_id)
        # Consider deleting the image file from disk as well
        # os.remove(os.path.join(app.config['UPLOAD_FOLDER'], item.image_filename))
        item.delete_instance()
        flash("آیتم با موفقیت حذف شد.", "success")
    except MenuItem.DoesNotExist:
        flash("آیتم یافت نشد.", "error")
    return redirect(url_for("admin_manage_items"))

@app.route("/admin/items/toggle_visibility/<int:item_id>")
@login_required
def admin_toggle_item_visibility(item_id):
    """Toggles the is_visible flag for a menu item."""
    try:
        item = MenuItem.get_by_id(item_id)
        item.is_visible = not item.is_visible
        item.save()
        flash(f"وضعیت نمایش آیتم '{item.name}' تغییر کرد.", "success")
    except MenuItem.DoesNotExist:
        flash("آیتم یافت نشد.", "error")
    return redirect(url_for("admin_manage_items"))

@app.route("/admin/categories")
@login_required
def admin_manage_categories():
    """Page to list, add, and link to edit/delete categories."""
    categories = Category.select()
    return render_template("manage_categories.html", categories=categories)

@app.route("/admin/categories/add", methods=["POST"])
@login_required
def admin_add_category():
    """Handles the form submission for adding a new category."""
    name = request.form.get("name")
    if name:
        try:
            Category.create(name=name)
            flash("دسته‌بندی با موفقیت اضافه شد.", "success")
        except Exception as e:
            flash(f"خطا در افزودن دسته‌بندی: {e}", "error")
    else:
        flash("نام دسته‌بندی نمی‌تواند خالی باشد.", "error")
    return redirect(url_for("admin_manage_categories"))

@app.route("/admin/categories/edit/<int:category_id>", methods=["GET", "POST"])
@login_required
def admin_edit_category(category_id):
    """Page to edit an existing category."""
    try:
        category = Category.get_by_id(category_id)
    except Category.DoesNotExist:
        flash("دسته‌بندی یافت نشد.", "error")
        return redirect(url_for("admin_manage_categories"))

    if request.method == "POST":
        new_name = request.form.get("name")
        if new_name:
            category.name = new_name
            category.save()
            flash("دسته‌بندی با موفقیت ویرایش شد.", "success")
            return redirect(url_for("admin_manage_categories"))
        else:
            flash("نام دسته‌بندی نمی‌تواند خالی باشد.", "error")

    return render_template("edit_category.html", category=category)

@app.route("/admin/categories/delete/<int:category_id>")
@login_required
def admin_delete_category(category_id):
    """Handles deletion of a category."""
    try:
        category = Category.get_by_id(category_id)
        # Optional: Check if any menu items are using this category before deleting
        if category.items.count() > 0:
            flash("نمی‌توان این دسته‌بندی را حذف کرد زیرا آیتم‌هایی به آن اختصاص دارند.", "error")
        else:
            category.delete_instance()
            flash("دسته‌بندی با موفقیت حذف شد.", "success")
    except Category.DoesNotExist:
        flash("دسته‌بندی یافت نشد.", "error")
    return redirect(url_for("admin_manage_categories"))


# --- QR Code Route ---
@app.route("/qr-code")
@login_required
def qr_code_page():
    """Generates and displays a QR code for the main menu page."""
    # Generate the URL for the main menu
    menu_url = url_for('menu', _external=True)

    # Generate the QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(menu_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    # Save image to a memory buffer
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    # Encode image to base64
    img_str = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return render_template("qr_code.html", qr_code_image=img_str)


if __name__ == "__main__":
    app.run(debug=True)
