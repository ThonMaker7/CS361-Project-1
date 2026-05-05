import zmq
import json

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5555")


print("\nNBA Filter Application\n\n")

def valid_position(value):
    return value.upper() in ['PG', 'SG', 'SF', 'PF', 'C']

def valid_height(value):
    parts = value.split('-')
    if len(parts) != 2:
        return False
    return parts[0].isdigit() and parts[1].isdigit()

def valid_age(value):
    return value.isdigit() and 18 <= int(value) <= 42

input_validators = {
    'Position': valid_position,
    'Age': valid_age,
    'Height': valid_height
}

def get_valid_value(filter_name):
    while True:
        value = input(f"Enter {filter_name} in the valid " \
                      "format: ").strip()
        if input_validators[filter_name](value):
            if filter_name == 'Position':
                return value.upper()
            return value
        print(f"Invalid {filter_name} format. Try again.\n")

def reprompt_function(first_choice, first_value):
    prompt_options = ['Position', 'Height', 'Age']
    remaining_options = []
    selections = {first_choice: first_value}

    for prompt in prompt_options:
        if prompt != first_choice:
            remaining_options.append(prompt)

    while len(remaining_options) > 0:
        if len(remaining_options) == 2:
            add_filter = input(f"You can also filter by " \
                               f"{remaining_options[0]} or " \
                               f"{remaining_options[1]}. Would you like to? " \
                                "(Y/N): ")
        else:
            add_filter = input(f"You can also filter by " \
                               f"{remaining_options[0]}. Would you like to? " \
                                "(Y/N): ")
            
        if add_filter == "Y":
            if len(remaining_options) == 2:
                while True:
                    reprompt_selection = input(f"Add {remaining_options[0]} " \
                                               f"or {remaining_options[1]}? " \
                                        ).strip().title()
                    if reprompt_selection in remaining_options:
                        value = get_valid_value(reprompt_selection)
                        selections[reprompt_selection] = value
                        remaining_options.remove(reprompt_selection)
                        break
                    else:
                        print("Invalid input. Try again. \n")
                
            else:
                reprompt_selection = remaining_options[0]
                value = get_valid_value(reprompt_selection)
                selections[reprompt_selection] = value
                remaining_options.remove(reprompt_selection)
        
        elif add_filter == "N":
            break
        else:
            print("Invalid input. Try again.\n")

    return selections


while True:
    prompt_choice_1 = input("Select which information you want to sort by:\n" \
        "Position (PG / SG / SF / PF / C)\nHeight (Foot-Inch format)\nAge " \
        "(number, 18 - 42)\nEnter choice: ").strip().title()
    if prompt_choice_1 in ['Position', 'Age', 'Height']:
        prompt_response_1 = get_valid_value(prompt_choice_1)
        filters = reprompt_function(prompt_choice_1, prompt_response_1)

        valid_stats = ['PPG', 'APG', 'RPG', 'FG%', '3P%', 'FT%', 
                       'SPG', 'BPG', '+/-']
        while True:
            statistic_filter = input("Enter a statistic you'd like to filter" \
            " your selections by (PPG, APG, RPG, FG%, 3P%, FT%, SPG, " \
            "BPG, +/-): ").strip().upper()
            if statistic_filter in valid_stats:
                break
            else:
                print("Invalid input. Try again.\n")

        break
    else:
        print("Invalid input. Try again.\n")

user_selections = {
    'filters': filters,
    'statistic_filter': statistic_filter
}

socket.send_string(json.dumps(user_selections))
reply = socket.recv()