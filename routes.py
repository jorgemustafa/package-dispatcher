from flask import (
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify,
)
from app import app, db
from models import Package
from helpers import classify_package


@app.route("/")
def index():
    """Main page showing the package sorting interface"""
    # Get package counts for each stack
    standard_count = Package.query.filter_by(classification="STANDARD").count()
    special_count = Package.query.filter_by(classification="SPECIAL").count()
    rejected_count = Package.query.filter_by(classification="REJECTED").count()

    # Get recent packages for history
    recent_packages = Package.query.order_by(Package.created_at.desc()).limit(10).all()

    return render_template(
        "index.html",
        standard_count=standard_count,
        special_count=special_count,
        rejected_count=rejected_count,
        recent_packages=recent_packages,
    )


@app.route("/process_package", methods=["POST"])
def process_package():
    """Process a new package submission"""
    try:
        # Get form data
        width = float(request.form.get("width", 0))
        height = float(request.form.get("height", 0))
        length = float(request.form.get("length", 0))
        mass = float(request.form.get("mass", 0))

        # Validate inputs
        if width <= 0 or height <= 0 or length <= 0 or mass <= 0:
            flash("All dimensions and mass must be positive numbers.", "error")
            return redirect(url_for("index"))

        # Classify the package
        result = classify_package(width, height, length, mass)

        # Create and save package record
        package = Package(
            width=width,
            height=height,
            length=length,
            mass=mass,
            volume=result["volume"],
            classification=result["classification"],
            is_bulky=result["is_bulky"],
            is_heavy=result["is_heavy"],
            reason=result["reason"],
        )

        db.session.add(package)
        db.session.commit()

        flash(
            f'Package classified as {result["classification"]}: {result["reason"]}',
            "success",
        )

    except ValueError:
        flash("Please enter valid numeric values for all fields.", "error")
    except Exception as e:
        flash(f"An error occurred: {str(e)}", "error")
        db.session.rollback()

    return redirect(url_for("index"))


@app.route("/clear_history", methods=["POST"])
def clear_history():
    """Clear all package history"""
    try:
        Package.query.delete()
        db.session.commit()
        flash("Package history cleared successfully.", "success")
    except Exception as e:
        flash(f"Error clearing history: {str(e)}", "error")
        db.session.rollback()

    return redirect(url_for("index"))


@app.route("/api/stats", methods=["GET"])
def api_stats():
    """API endpoint to get current statistics"""
    standard_count = Package.query.filter_by(classification="STANDARD").count()
    special_count = Package.query.filter_by(classification="SPECIAL").count()
    rejected_count = Package.query.filter_by(classification="REJECTED").count()
    total_count = Package.query.count()

    return jsonify(
        {
            "standard": standard_count,
            "special": special_count,
            "rejected": rejected_count,
            "total": total_count,
        }
    )
