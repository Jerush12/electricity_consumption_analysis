import sys
import os

# ensure project root is on sys.path
PROJECT_ROOT = os.path.dirname(__file__)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# import and run pipeline
from src import main

if __name__ == '__main__':
    # allow passing data path as first arg, otherwise use default data path
    if len(sys.argv) > 1:
        data_path = sys.argv[1]
    else:
        data_path = os.path.join(PROJECT_ROOT, 'data', 'household_power_consumption.txt')
    print('Using data path:', data_path)
    main.run_pipeline(data_path)
