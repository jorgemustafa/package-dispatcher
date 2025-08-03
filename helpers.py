import pandas as pd
from app import db, app
from flask import jsonify
from models import Package

def classify_package(width, height, length, mass):
    """
    Classify a package based on dimensions and mass

    Returns:
        dict: Contains classification, is_bulky, is_heavy, and reason
    """

    volume = width * height * length

    # Check if package is bulky
    is_bulky = volume >= 1000000 or width >= 150 or height >= 150 or length >= 150

    # Check if package is heavy
    is_heavy = mass >= 20

    # Determine classification
    if is_bulky and is_heavy:
        classification = "REJECTED"
        reason = "Package is both bulky and heavy"
    elif is_bulky or is_heavy:
        classification = "SPECIAL"
        if is_bulky and not is_heavy:
            reason = "Package is bulky but not heavy"
        else:
            reason = "Package is heavy but not bulky"
    else:
        classification = "STANDARD"
        reason = "Package is neither bulky nor heavy"

    return {
        "classification": classification,
        "is_bulky": is_bulky,
        "is_heavy": is_heavy,
        "reason": reason,
        "volume": volume,
    }


def import_data_from_csv():
    """Endpoint that imports CSV files into the database"""
    try:

        skipped_count = 0
        def handle_bad_lines(line):
            nonlocal skipped_count
            if len(line) > 4:
                return line[:4]
            elif len(line) < 4:
                skipped_count += 1
                return None
            return line

        df = pd.read_csv(
            "packages.csv",
            sep=",",
            skip_blank_lines=True,
            on_bad_lines=handle_bad_lines,
            engine='python'
        )

        # Normalize column names (lowercase, strip)
        df.columns = df.columns.str.lower().str.strip()

        # Remove unnamed columns
        df = df.loc[:, ~df.columns.str.contains("^Unnamed")]

        required_columns = {"width", "height", "length", "mass"}
        missing_columns = required_columns.difference(df.columns)
        if missing_columns:
            return (
                jsonify(
                    {
                        "error": f"CSV file is missing required columns: {', '.join(missing_columns)}. "
                        "Check for variations like capitalization or extra spaces."
                    }
                ),
                400,
            )

        for col in required_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

        df = df.dropna(subset=required_columns)

        packages = []
        for index, row in df.iterrows():
            try:
                width = float(row["width"])
                height = float(row["height"])
                length = float(row["length"])
                mass = float(row["mass"])

                if width <= 0 or height <= 0 or length <= 0 or mass <= 0:
                    print(f"Incorrect value in the row: {index - 1}")
                    skipped_count += 1
                    continue

                result = classify_package(width, height, length, mass)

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

                packages.append(package)

            except Exception as err:
                skipped_count += 1
                print(f"Error processing row: {err}")
                continue

        # Batch add and commit
        db.session.add_all(packages)
        db.session.commit()

        total_imported = len(packages)

        return (
            jsonify(
                {
                    "success": True,
                    "imported": total_imported,
                    "skipped": skipped_count,
                    "total_rows": len(df) + skipped_count,
                }
            ),
            200,
        )

    except FileNotFoundError:
        return jsonify({"error": "CSV file 'packages.csv' not found."}), 404
    except Exception as e:
        db.session.rollback()
        print(str(e))
        return jsonify({"error": str(e)}, 500)


if __name__ == '__main__':
    with app.app_context():
        result = import_data_from_csv()
        print(result[0].get_json())