"""Simple restaurant ordering app.

Choose a category, add menu items to the order, and open the final bill.
"""

import os
import sys
import datetime

import pygame
MENU = {
    "Starters": {
        "Samosa": 30,
        "Chicken 65": 170,
        "French Fries": 100,
        "Paneer Tikka": 150,
        "Hot & sour soap": 80,
        "Mutton soup": 120,
    },
    "Main Course": {
        "Chicken Biriyani": 190,
        "Porotta & Beef Roast": 160,
        "Appam & Pork Fry": 180,
        "Butter Naan & Butter Chicken": 200,
        "Alfahm mandi quarter": 120,
        "kabsa fry": 100,
        "Mutton biriyani": 250,
        "Paalkappa & beef": 180,
    },
    "Breads": {
        "Porotta": 15,
        "Naan": 30,
        "Garlic Naan": 45,
        "Butter Naan": 40,
        "Romali Roti": 25,
    },
    "Grills": {
        "Normal Alfaham": {"Quarter": 120, "Half": 230, "Full": 440},
        "Peri Peri Alfaham": {"Quarter": 140, "Half": 270, "Full": 520},
        "Honey Chilli Alfaham": {"Quarter": 150, "Half": 290, "Full": 550},
        "Afghani Alfaham": {"Quarter": 160, "Half": 310, "Full": 590},
        "Normal BBQ": {"Quarter": 110, "Half": 210, "Full": 400},
        "Peri Peri BBQ": {"Quarter": 130, "Half": 250, "Full": 480},
        "Arabic BBQ": {"Quarter": 140, "Half": 270, "Full": 520},
    },
    "Desserts": {
        "Gulab Jamun": 60,
        "Ice Cream": 70,
        "Payasam": 50,
        "Brownie with Ice Cream": 110,
    },
    "Juice and Shakes": {
        "Orange Juice": 60,
        "Watermelon Juice": 50,
        "Mango Shake": 80,
        "Fresh Lime Soda": 40,
        "Oreo shake": 90,
        "Kitkat shake": 100,
        "Darkfantasy shake": 100,
        "Chocolate shake": 80,
        "Chickoo shake": 80,
        "Sharjah shake": 80,
    },
}

TAX_RATE = 0.05


CURRENCY = "₹"

SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 750
SIDEBAR_WIDTH = 235

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Paragon Restaurant - Menu and Bill")
clock = pygame.time.Clock()


# ---------------------------------------------------------------------
# Colours and fonts
# ---------------------------------------------------------------------
ORANGE = (249, 115, 22)
DARK_TEXT = (17, 24, 39)
GREEN = (22, 163, 74)
RED = (220, 38, 38)
BACKGROUND = (248, 248, 248)
WHITE = (255, 255, 255)
BORDER = (229, 231, 235)
GREY = (107, 114, 128)
LIGHT_ORANGE = (255, 237, 213)
PALE_GREY = (243, 244, 246)


def load_font(file_name, size):
    """Load a project font, or use Arial if that font file is missing."""

    if os.path.exists(file_name):
        return pygame.font.Font(file_name, size)
    else:
        return pygame.font.SysFont("arial", size)


REGULAR_FONT_FILE = "fonts/Inter-Regular.otf"
BOLD_FONT_FILE = "fonts/Inter-Bold.otf"

font_small = load_font(REGULAR_FONT_FILE, 12)
font_regular = load_font(REGULAR_FONT_FILE, 14)
font_bold = load_font(BOLD_FONT_FILE, 14)
font_medium = load_font(REGULAR_FONT_FILE, 16)
font_medium_bold = load_font(BOLD_FONT_FILE, 16)
font_title = load_font(BOLD_FONT_FILE, 26)
font_receipt = load_font("fonts/DejaVuSansMono.ttf", 16)


# ---------------------------------------------------------------------
# Things the program remembers while it is running
# ---------------------------------------------------------------------
category_names = list(MENU.keys())
selected_category = category_names[0]

# Each order row has a name, size, price, and quantity.
# Example: {"name": "Samosa", "size": "", "price": 30, "quantity": 2}
order = []

buttons = []
images = {}
menu_scroll = 0
order_scroll = 0
bill_scroll = 0
bill_is_open = False
bill_lines = []
message_text = ""
message_until = 0


# ---------------------------------------------------------------------
# Small drawing helpers
# ---------------------------------------------------------------------
def draw_text(text, x, y, font, color=DARK_TEXT):
    """Draw text with its top-left corner at x, y."""

    picture = font.render(str(text), True, color)
    screen.blit(picture, (x, y))


def draw_centered_text(text, x, y, font, color=DARK_TEXT):
    """Draw text centered around the point x, y."""

    picture = font.render(str(text), True, color)
    text_box = picture.get_rect(center=(x, y))
    screen.blit(picture, text_box)


def draw_button(rectangle, label, action, value=None, style="white"):
    """Draw a button and remember its action for mouse clicks."""

    if style == "orange":
        fill_color = ORANGE
        text_color = WHITE
        draw_border = False
    elif style == "green":
        fill_color = GREEN
        text_color = WHITE
        draw_border = False
    elif style == "red":
        fill_color = WHITE
        text_color = RED
        draw_border = True
    elif style == "category_selected":
        fill_color = LIGHT_ORANGE
        text_color = ORANGE
        draw_border = False
    else:
        fill_color = WHITE
        text_color = DARK_TEXT
        draw_border = True

    pygame.draw.rect(screen, fill_color, rectangle, border_radius=7)

    if draw_border:
        pygame.draw.rect(screen, BORDER, rectangle, width=1, border_radius=7)

    draw_centered_text(label, rectangle.centerx, rectangle.centery, font_regular, text_color)

    # When a menu list is clipped for scrolling, only its visible part should
    # respond to clicks. For normal buttons, the clip is the whole screen.
    visible_rectangle = rectangle.clip(screen.get_clip())
    if visible_rectangle.width > 0 and visible_rectangle.height > 0:
        buttons.append((visible_rectangle, action, value))


def make_image_name(dish_name):
    """Turn a dish name into the matching image file name."""

    image_name = ""

    for letter in dish_name.lower():
        if letter.isalnum():
            image_name = image_name + letter
        elif image_name != "" and image_name[-1] != "_":
            image_name = image_name + "_"

    return image_name.strip("_")


def get_dish_image(dish_name, image_size):
    """Load and resize a dish picture. Return None if no picture is available."""

    cache_key = dish_name + str(image_size)

    if cache_key in images:
        return images[cache_key]

    image = None
    image_base = os.path.join("images", make_image_name(dish_name))
    image_extensions = [".png", ".jpg", ".jpeg", ".gif"]

    for extension in image_extensions:
        image_path = image_base + extension

        if os.path.exists(image_path):
            try:
                image = pygame.image.load(image_path).convert_alpha()
                old_width = image.get_width()
                old_height = image.get_height()
                biggest_side = max(old_width, old_height)
                scale = image_size / biggest_side
                new_width = max(1, int(old_width * scale))
                new_height = max(1, int(old_height * scale))
                image = pygame.transform.smoothscale(image, (new_width, new_height))
            except pygame.error:
                image = None

            break

    images[cache_key] = image
    return image


def draw_dish_picture(rectangle, dish_name):
    """Draw a dish picture, or show its first letter when there is no picture."""

    pygame.draw.rect(screen, LIGHT_ORANGE, rectangle, border_radius=8)
    dish_image = get_dish_image(dish_name, rectangle.width)

    if dish_image is not None:
        image_rectangle = dish_image.get_rect(center=rectangle.center)
        screen.blit(dish_image, image_rectangle)
    else:
        first_letter = dish_name[0].upper()
        draw_centered_text(first_letter, rectangle.centerx, rectangle.centery, font_title, ORANGE)


def shortened_name(name, max_length):
    """Shorten long names so they fit in one line."""

    if len(name) <= max_length:
        return name
    else:
        return name[:max_length - 3] + "..."


def format_money(amount):
    """Show an amount using the restaurant's currency symbol."""

    return CURRENCY + format(amount, ",.2f")


# ---------------------------------------------------------------------
# Menu and category screens
# ---------------------------------------------------------------------
def draw_sidebar():
    """Draw the restaurant name and the menu category buttons."""

    sidebar = pygame.Rect(0, 0, SIDEBAR_WIDTH, SCREEN_HEIGHT)
    pygame.draw.rect(screen, WHITE, sidebar)
    pygame.draw.line(screen, BORDER, (SIDEBAR_WIDTH - 1, 0), (SIDEBAR_WIDTH - 1, SCREEN_HEIGHT))

    draw_text("PARAGON", 24, 32, font_title, ORANGE)
    draw_text("Restaurant Menu", 25, 68, font_small, GREY)
    draw_text("CHOOSE A CATEGORY", 24, 122, font_bold, GREY)

    y = 150
    for category_name in category_names:
        category_rectangle = pygame.Rect(14, y, SIDEBAR_WIDTH - 28, 44)

        if category_name == selected_category:
            style = "category_selected"
        else:
            style = "white"

        draw_button(category_rectangle, category_name, "choose_category", category_name, style)
        y = y + 52

    draw_text("Click a dish to add it.", 22, SCREEN_HEIGHT - 55, font_small, GREY)


def draw_menu_card(rectangle, dish_name, dish_price):
    """Draw one menu item, including its add button or grill-size buttons."""

    pygame.draw.rect(screen, WHITE, rectangle, border_radius=8)
    pygame.draw.rect(screen, BORDER, rectangle, width=1, border_radius=8)

    picture_rectangle = pygame.Rect(rectangle.x + 10, rectangle.y + 10, 58, 58)
    draw_dish_picture(picture_rectangle, dish_name)

    name_rectangle = pygame.Rect(rectangle.x + 78, rectangle.y + 12, rectangle.width - 88, 50)
    name_text = shortened_name(dish_name, 20)
    draw_text(name_text, name_rectangle.x, name_rectangle.y, font_bold, DARK_TEXT)

    if isinstance(dish_price, dict):
        # Grill items have a separate button for each portion size.
        draw_text("Choose a size:", rectangle.x + 12, rectangle.y + 82, font_small, GREY)

        size_names = list(dish_price.keys())
        button_width = (rectangle.width - 28) // 3
        button_y = rectangle.y + 112

        for size_index in range(len(size_names)):
            size_name = size_names[size_index]
            size_price = dish_price[size_name]
            button_x = rectangle.x + 10 + size_index * (button_width + 4)
            size_rectangle = pygame.Rect(button_x, button_y, button_width, 38)
            size_label = size_name[:1] + " " + str(size_price)
            item_details = (dish_name, size_name, size_price)
            draw_button(size_rectangle, size_label, "add_item", item_details, "orange")
    else:
        # Other menu items have one price and one Add button.
        draw_text("Price: " + format_money(dish_price), rectangle.x + 12, rectangle.y + 86, font_regular, GREY)

        add_rectangle = pygame.Rect(rectangle.x + 10, rectangle.y + 124, rectangle.width - 20, 38)
        item_details = (dish_name, "", dish_price)
        draw_button(add_rectangle, "Add to Order", "add_item", item_details, "orange")


def draw_menu():
    """Draw menu items for the currently selected category."""

    panel = pygame.Rect(250, 18, 700, SCREEN_HEIGHT - 36)
    pygame.draw.rect(screen, BACKGROUND, panel, border_radius=10)

    draw_text(selected_category, panel.x + 18, panel.y + 12, font_title, DARK_TEXT)
    draw_text("Scroll to see more items", panel.x + 18, panel.y + 47, font_small, GREY)

    item_area = pygame.Rect(panel.x + 12, panel.y + 78, panel.width - 24, panel.height - 92)
    dishes = list(MENU[selected_category].items())

    number_of_columns = 3
    space_between_cards = 10
    card_width = (item_area.width - (number_of_columns - 1) * space_between_cards) // number_of_columns
    card_height = 176
    row_height = card_height + space_between_cards
    number_of_rows = (len(dishes) + number_of_columns - 1) // number_of_columns
    full_menu_height = number_of_rows * row_height
    visible_menu_height = item_area.height
    biggest_scroll = full_menu_height - visible_menu_height

    if biggest_scroll < 0:
        biggest_scroll = 0

    global menu_scroll
    if menu_scroll > biggest_scroll:
        menu_scroll = biggest_scroll
    if menu_scroll < 0:
        menu_scroll = 0

    # Draw only the part of the menu inside the menu area.
    screen.set_clip(item_area)

    for dish_index in range(len(dishes)):
        dish_name = dishes[dish_index][0]
        dish_price = dishes[dish_index][1]
        column = dish_index % number_of_columns
        row = dish_index // number_of_columns

        card_x = item_area.x + column * (card_width + space_between_cards)
        card_y = item_area.y + row * row_height - menu_scroll
        card_rectangle = pygame.Rect(card_x, card_y, card_width, card_height)
        draw_menu_card(card_rectangle, dish_name, dish_price)

    screen.set_clip(None)


# ---------------------------------------------------------------------
# Order and totals
# ---------------------------------------------------------------------
def item_display_name(order_item):
    """Return the name shown for an item in the order."""

    if order_item["size"] == "":
        return order_item["name"]
    else:
        return order_item["name"] + " (" + order_item["size"] + ")"


def add_item_to_order(item_details):
    """Add one menu item, or add one to its existing quantity."""

    dish_name = item_details[0]
    dish_size = item_details[1]
    dish_price = item_details[2]
    item_was_found = False

    for order_item in order:
        if order_item["name"] == dish_name and order_item["size"] == dish_size:
            order_item["quantity"] = order_item["quantity"] + 1
            item_was_found = True
            break

    if item_was_found == False:
        new_order_item = {
            "name": dish_name,
            "size": dish_size,
            "price": dish_price,
            "quantity": 1,
        }
        order.append(new_order_item)


def change_item_quantity(order_index, amount):
    """Increase or decrease one order item's quantity."""

    if order_index < 0 or order_index >= len(order):
        return

    order[order_index]["quantity"] = order[order_index]["quantity"] + amount

    if order[order_index]["quantity"] <= 0:
        order.pop(order_index)


def calculate_totals():
    """Calculate and return the subtotal, tax, and final total."""

    subtotal = 0

    for order_item in order:
        item_total = order_item["price"] * order_item["quantity"]
        subtotal = subtotal + item_total

    tax = round(subtotal * TAX_RATE, 2)
    total = subtotal + tax
    return subtotal, tax, total


def draw_order_panel():
    """Draw the current order, quantity controls, and bill buttons."""

    panel = pygame.Rect(966, 18, 418, SCREEN_HEIGHT - 36)
    pygame.draw.rect(screen, WHITE, panel, border_radius=10)
    pygame.draw.rect(screen, BORDER, panel, width=1, border_radius=10)

    draw_text("Your Order", panel.x + 18, panel.y + 14, font_title, DARK_TEXT)
    draw_text(str(len(order)) + " item type(s)", panel.x + 20, panel.y + 50, font_small, GREY)

    order_area = pygame.Rect(panel.x + 12, panel.y + 82, panel.width - 24, 390)
    row_height = 64
    full_order_height = len(order) * row_height
    biggest_scroll = full_order_height - order_area.height

    if biggest_scroll < 0:
        biggest_scroll = 0

    global order_scroll
    if order_scroll > biggest_scroll:
        order_scroll = biggest_scroll
    if order_scroll < 0:
        order_scroll = 0

    screen.set_clip(order_area)

    if len(order) == 0:
        draw_centered_text("Your order is empty.", order_area.centerx, order_area.y + 35, font_regular, GREY)
        draw_centered_text("Click a menu item to add it.", order_area.centerx, order_area.y + 58, font_small, GREY)
    else:
        for item_index in range(len(order)):
            order_item = order[item_index]
            row_y = order_area.y + item_index * row_height - order_scroll
            row_rectangle = pygame.Rect(order_area.x, row_y, order_area.width, row_height - 6)
            pygame.draw.rect(screen, BACKGROUND, row_rectangle, border_radius=7)

            item_name = item_display_name(order_item)
            draw_text(shortened_name(item_name, 28), row_rectangle.x + 8, row_rectangle.y + 7, font_bold)

            line_total = order_item["price"] * order_item["quantity"]
            details = format_money(order_item["price"]) + " x " + str(order_item["quantity"])
            draw_text(details + " = " + format_money(line_total), row_rectangle.x + 8, row_rectangle.y + 32, font_small, GREY)

            minus_rectangle = pygame.Rect(row_rectangle.right - 62, row_rectangle.y + 15, 24, 28)
            plus_rectangle = pygame.Rect(row_rectangle.right - 32, row_rectangle.y + 15, 24, 28)
            draw_button(minus_rectangle, "-", "change_quantity", (item_index, -1))
            draw_button(plus_rectangle, "+", "change_quantity", (item_index, 1), "orange")

    screen.set_clip(None)

    subtotal, tax, total = calculate_totals()
    summary_y = panel.y + 490

    pygame.draw.line(screen, BORDER, (panel.x + 16, summary_y), (panel.right - 16, summary_y))
    draw_text("Subtotal", panel.x + 18, summary_y + 18, font_regular, GREY)
    draw_text(format_money(subtotal), panel.right - 18 - font_regular.size(format_money(subtotal))[0], summary_y + 18, font_regular)

    tax_label = "Tax (" + str(int(TAX_RATE * 100)) + "%)"
    draw_text(tax_label, panel.x + 18, summary_y + 48, font_regular, GREY)
    draw_text(format_money(tax), panel.right - 18 - font_regular.size(format_money(tax))[0], summary_y + 48, font_regular)

    draw_text("Total", panel.x + 18, summary_y + 82, font_title, DARK_TEXT)
    draw_text(format_money(total), panel.right - 18 - font_title.size(format_money(total))[0], summary_y + 82, font_title, ORANGE)

    clear_rectangle = pygame.Rect(panel.x + 16, panel.bottom - 70, 130, 44)
    bill_rectangle = pygame.Rect(panel.x + 156, panel.bottom - 70, panel.width - 172, 44)
    draw_button(clear_rectangle, "Clear Order", "clear_order", style="red")
    draw_button(bill_rectangle, "Final Bill", "open_bill", style="green")


# ---------------------------------------------------------------------
# Final bill
# ---------------------------------------------------------------------
def create_bill_lines():
    """Make the text lines that appear in the final bill window."""

    subtotal, tax, total = calculate_totals()
    current_time = datetime.datetime.now().strftime("%d %b %Y  %I:%M %p")
    lines = []

    lines.append("PARAGON RESTAURANT".center(42))
    lines.append("FINAL BILL".center(42))
    lines.append(current_time.center(42))
    lines.append("=" * 42)
    lines.append("ITEM                         QTY       TOTAL")
    lines.append("-" * 42)

    for order_item in order:
        item_name = item_display_name(order_item)
        item_name = shortened_name(item_name, 26)
        quantity = order_item["quantity"]
        line_total = order_item["price"] * quantity

        bill_line = item_name.ljust(27)
        bill_line = bill_line + str(quantity).rjust(4)
        bill_line = bill_line + format_money(line_total).rjust(11)
        lines.append(bill_line)

    lines.append("-" * 42)
    lines.append("Subtotal".ljust(30) + format_money(subtotal).rjust(12))
    lines.append(("Tax (" + str(int(TAX_RATE * 100)) + "%)").ljust(30) + format_money(tax).rjust(12))
    lines.append("GRAND TOTAL".ljust(30) + format_money(total).rjust(12))
    lines.append("=" * 42)
    lines.append("Thank you! Visit again.".center(42))

    return lines


def draw_bill_window():
    """Draw the final bill on top of the ordering screen."""

    shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 150))
    screen.blit(shade, (0, 0))

    bill_box = pygame.Rect(410, 65, 580, 620)
    pygame.draw.rect(screen, WHITE, bill_box, border_radius=12)
    pygame.draw.rect(screen, BORDER, bill_box, width=1, border_radius=12)

    draw_centered_text("Final Bill", bill_box.centerx, bill_box.y + 34, font_title, DARK_TEXT)

    text_area = pygame.Rect(bill_box.x + 28, bill_box.y + 72, bill_box.width - 56, bill_box.height - 155)
    screen.set_clip(text_area)

    line_y = text_area.y - bill_scroll
    for bill_line in bill_lines:
        draw_text(bill_line, text_area.x, line_y, font_receipt, DARK_TEXT)
        line_y = line_y + 25

    screen.set_clip(None)

    done_rectangle = pygame.Rect(bill_box.x + 28, bill_box.bottom - 62, bill_box.width - 56, 42)
    draw_button(done_rectangle, "Done", "close_bill", style="green")


def open_final_bill():
    """Open the bill if the order contains at least one item."""

    global bill_is_open, bill_lines, bill_scroll, message_text, message_until

    if len(order) == 0:
        message_text = "Add an item before making the bill."
        message_until = pygame.time.get_ticks() + 2500
    else:
        bill_lines = create_bill_lines()
        bill_scroll = 0
        bill_is_open = True


def handle_button_click(action, value):
    """Perform the action belonging to the button that was clicked."""

    global selected_category, menu_scroll, order_scroll
    global bill_is_open, message_text, message_until

    if action == "choose_category":
        selected_category = value
        menu_scroll = 0
    elif action == "add_item":
        add_item_to_order(value)
    elif action == "change_quantity":
        item_index = value[0]
        amount = value[1]
        change_item_quantity(item_index, amount)
        order_scroll = 0
    elif action == "clear_order":
        order.clear()
        order_scroll = 0
        message_text = "Order cleared."
        message_until = pygame.time.get_ticks() + 1800
    elif action == "open_bill":
        open_final_bill()
    elif action == "close_bill":
        bill_is_open = False
        order.clear()
        order_scroll = 0
    else:
        # There are no other buttons in this simple version.
        return


def handle_click(mouse_position):
    """Find and run the button under the mouse."""

    if bill_is_open:
        for button_details in reversed(buttons):
            rectangle = button_details[0]
            action = button_details[1]
            if action == "close_bill" and rectangle.collidepoint(mouse_position):
                handle_button_click(button_details[1], button_details[2])
                return
        return

    for button_details in reversed(buttons):
        rectangle = button_details[0]
        action = button_details[1]
        value = button_details[2]

        if rectangle.collidepoint(mouse_position):
            handle_button_click(action, value)
            return


def handle_mouse_wheel(wheel_change):
    """Scroll the menu, the order, or the bill with the mouse wheel."""

    global menu_scroll, order_scroll, bill_scroll

    mouse_position = pygame.mouse.get_pos()

    if bill_is_open:
        if wheel_change > 0:
            bill_scroll = bill_scroll - 50
        elif wheel_change < 0:
            bill_scroll = bill_scroll + 50

        if bill_scroll < 0:
            bill_scroll = 0
        biggest_bill_scroll = len(bill_lines) * 25 - 465
        if biggest_bill_scroll < 0:
            biggest_bill_scroll = 0
        if bill_scroll > biggest_bill_scroll:
            bill_scroll = biggest_bill_scroll
        return

    menu_area = pygame.Rect(262, 96, 676, 640)
    order_area = pygame.Rect(978, 100, 394, 390)

    if menu_area.collidepoint(mouse_position):
        if wheel_change > 0:
            menu_scroll = menu_scroll - 50
        elif wheel_change < 0:
            menu_scroll = menu_scroll + 50
    elif order_area.collidepoint(mouse_position):
        if wheel_change > 0:
            order_scroll = order_scroll - 50
        elif wheel_change < 0:
            order_scroll = order_scroll + 50

    if menu_scroll < 0:
        menu_scroll = 0
    if order_scroll < 0:
        order_scroll = 0


def draw_message():
    """Show a short message when the user tries an unavailable action."""

    if message_text != "" and pygame.time.get_ticks() < message_until:
        message_box = pygame.Rect(410, SCREEN_HEIGHT - 62, 580, 42)
        pygame.draw.rect(screen, DARK_TEXT, message_box, border_radius=8)
        draw_centered_text(message_text, message_box.centerx, message_box.centery, font_regular, WHITE)


# ---------------------------------------------------------------------
# Main program
# ---------------------------------------------------------------------
def main():
    """Draw the ordering screen and respond to mouse and keyboard events."""

    global bill_scroll, bill_is_open
    running = True

    while running:
        screen.fill(BACKGROUND)
        buttons.clear()

        draw_sidebar()
        draw_menu()
        draw_order_panel()

        if bill_is_open:
            draw_bill_window()

        draw_message()
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                handle_click(event.pos)
            elif event.type == pygame.MOUSEWHEEL:
                handle_mouse_wheel(event.y)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if bill_is_open:
                    bill_is_open = False

        clock.tick(30)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
