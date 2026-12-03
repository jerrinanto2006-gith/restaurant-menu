Restaurant Menu
===============

A desktop restaurant ordering and billing app built with Python and Pygame CE.

What’s included
---------------
- main.py: the ordering screen and final bill
- images/: dish pictures used by the app
- fonts/: fonts used by the app
- requirements.txt: the Python package needed to run it

Run it
------
1. Install Python 3.
2. Download and unzip this project, or clone the repository from GitHub.
3. Open a terminal in the unzipped `restaurant-menu` folder.
4. Create a virtual environment and install the package:

   macOS or Linux:

       python3 -m venv .venv
       ./.venv/bin/python -m pip install -r requirements.txt
       ./.venv/bin/python main.py

   Windows:

       py -m venv .venv
       .venv/Scripts/python.exe -m pip install -r requirements.txt
       .venv/Scripts/python.exe main.py

Run `main.py` from the project folder so it can find the images and fonts.

How to use it
-------------
1. Choose a category on the left.
2. Click an item to add it to the order.
3. For grill items, choose Quarter, Half, or Full.
4. Use + and - to change quantities.
5. Click Final Bill to see the total, including 5% tax.
6. Click Done to close the bill and clear the order.

This simple ordering screen does not use the old database file or include the
old dashboard, stock tools, dish-editing tools, or saved order history.
