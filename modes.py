
MODES = {
    "Explore": {
        "description": "Ask general financial questions.",
        "use_personal_data": False,
        "use_demo_data": False
    },

    "Demo": {
        "description": "Explore WealthNest using synthetic financial data.",
        "use_personal_data": True,
        "use_demo_data": True
    },

    "Personal": {
        "description": "Get answers using your own financial data.",
        "use_personal_data": True,
        "use_demo_data": False
    }
}


def get_mode_details(mode):

    if mode not in MODES:
        raise ValueError("Invalid WealthNest mode")

    return MODES[mode]


def display_modes():

    print("\n========== WELCOME TO WEALTHNEST ==========")

    for number, (mode, details) in enumerate(MODES.items(), start=1):

        print(f"\n{number}. {mode}")
        print(details["description"])


def select_mode():

    display_modes()

    while True:

        choice = input("\nChoose your mode (1/2/3): ").strip()

        mode_mapping = {
            "1": "Explore",
            "2": "Demo",
            "3": "Personal"
        }

        if choice in mode_mapping:

            selected_mode = mode_mapping[choice]

            print(f"\nYou selected: {selected_mode}")

            return selected_mode

        print("Invalid choice. Please select 1, 2 or 3.")


if __name__ == "__main__":

    selected = select_mode()

    print("\nMode details:")
    print(get_mode_details(selected))
