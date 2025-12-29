import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.data_base import UserDatabase
from tabulate import tabulate

"""Test Module to save and display metrics."""
def save_metrics(user_id, fev1=None, fvc=None, ic=None, frc=None, vc=None, tv=None):

    db = UserDatabase()
    db.create_metrics_table()

    # Save into metrics.db
    db.save_or_update_metrics(
        user_id=user_id,
        fvc=fvc,
        fev1=fev1,      
        vc=vc,
        ic=ic,
        frc=frc,
        tv=tv  # optional, defaults to None if not provided
    )

    # Fetch today's record
    row = db.get_metrics_for_today(user_id)

    if row:
        headers = ["ID", "User ID", "Date", "FVC", "FEV1", "IC", "VC", "FRC", "TV"]
        print("\n📊 Today's Metrics")
        print(tabulate([row], headers=headers, tablefmt="fancy_grid"))

    db.close()


if __name__ == "__main__":
    # call the function from main game

    save_metrics(
        user_id=1,
        fev1=3.3,
        fvc=3.0,
        ic=2.5,
        frc=3.5,
        vc=3.8,
        tv=9  
    )
