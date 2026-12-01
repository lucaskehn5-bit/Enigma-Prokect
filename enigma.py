import string

ALPHABET = string.ascii_uppercase
ROTOR_WIRINGS = [
"EKMFLGDQVZNTOWYHXUSPAIBRCJ",
"AJDKSIRUXBLHWTMCQGZNPYFVOE",
"BDFHJLCPRTXVZNYEIWGAKMUSQO",
]
REFLECTOR = "YRUHQSLDPXNGOKMIEBFZCWVJAT"

def normalize(message):
    ##Keep only English A-Z letters, uppercase.
    return "".join(c for c in message.upper() if c in ALPHABET)


def make_plugboard(pairs):
    """Build disjoint, reciprocal letter swaps."""
    mapping = {c: c for c in ALPHABET}
    used = set()
    for a, b in pairs:
        if a not in ALPHABET or b not in ALPHABET or a == b:
            raise ValueError("Invalid plugboard pair")
        if a in used or b in used:
            raise ValueError("Plugboard letter reused")
        used.update((a, b))
        mapping[a], mapping[b] = b, a
    return mapping

    
def rotor_transform(index, wiring, position, reverse=False):
    """Apply rotor wiring with a positional offset."""
    shifted = (index + position) % 26
    if reverse:
        mapped = wiring.index(ALPHABET[shifted])
    else:
        mapped = ALPHABET.index(wiring[shifted])
    return (mapped - position) % 26


class EnigmaMachine:
    def __init__(self, rotor_positions="AAA", plugboard_pairs=None,
        rotor_order=(0, 1, 2)):
        if (len(rotor_positions) != 3 or
            any(c not in ALPHABET for c in rotor_positions)):
                raise ValueError("Positions must be 3 uppercase A-Z letters")
        if sorted(rotor_order) != [0, 1, 2]:
            raise ValueError("Rotor order must contain 0, 1, 2 once")
        
        self.order = tuple(rotor_order)
        self.wirings = [ROTOR_WIRINGS[i] for i in self.order]
        self.initial_positions = [ALPHABET.index(c) for c in rotor_positions]
        self.positions = self.initial_positions.copy()
        self.pairs = list(plugboard_pairs or [])
        self.plugboard = make_plugboard(self.pairs)


    def reset(self):
        """Restore the original rotor positions."""
        self.positions = self.initial_positions.copy()
    
    def step_rotors(self):
        """Advance right rotor, carrying like an odometer."""
        self.positions[2] += 1
        if self.positions[2] == 26:
            self.positions[2] = 0
            self.positions[1] += 1
        if self.positions[1] == 26:
            self.positions[1] = 0
            self.positions[0] = (self.positions[0] + 1) % 26


    def encrypt_letter(self, letter):
        """Encrypt one uppercase letter using the full path."""
        if len(letter) != 1 or letter not in ALPHABET:
            raise ValueError("Expected one uppercase A-Z letter")
        self.step_rotors()
        index = ALPHABET.index(self.plugboard[letter])
        for i in (2, 1, 0):
            index = rotor_transform(index, self.wirings[i],
            self.positions[i])
        index = ALPHABET.index(REFLECTOR[index])
        for i in (0, 1, 2):
            index = rotor_transform(index, self.wirings[i],
            self.positions[i], reverse=True)
        return self.plugboard[ALPHABET[index]]


    def encrypt_message(self, message):
        """Encrypt normalized text; also used for decryption."""
        return "".join(self.encrypt_letter(c) for c in normalize(message))


def find_crib_positions(ciphertext, crib):
    """Return 0-based offsets with no plaintext/ciphertext matches."""
    ciphertext, crib = normalize(ciphertext), normalize(crib)
    if not ciphertext or not crib:
        raise ValueError("Ciphertext and crib must contain letters")
    return [start for start in range(len(ciphertext) - len(crib) + 1)
        if all(a != b for a, b in
            zip(ciphertext[start:start + len(crib)], crib))]


def read_settings():
    positions = input("Starting positions (e.g., AAA): ").strip().upper()
    order_text = input("Rotor order (e.g., 123): ").strip()
    if sorted(order_text) != ["1", "2", "3"]:
        raise ValueError("Rotor order must be 123 in any order")
    order = tuple(int(c) - 1 for c in order_text)
    raw = input("Plugboard pairs (e.g., AF BT), or blank: ").upper()
    pairs = []
    for token in raw.split():
        if len(token) != 2:
            raise ValueError("Each plugboard pair must have 2 letters")
        pairs.append((token[0], token[1]))
    return positions, order, pairs


def main():
    positions, order, pairs = "AAA", (0, 1, 2), ["A1A"]
    while True:
        print("\n1 Configure 2 Encrypt 3 Decrypt")
        print("4 Show settings 5 Crib analysis 6 Exit")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                new_positions, new_order, new_pairs = read_settings()
                EnigmaMachine(new_positions, new_pairs, new_order)
                positions, order, pairs = new_positions, new_order, new_pairs
                print("Configuration saved")
            elif choice in ("2", "3"):
                message = input("Enter text: ")
                machine = EnigmaMachine(positions, pairs, order)
                print("Result:", machine.encrypt_message(message))
            elif choice == "4":
                print("Positions:", positions)
                print("Rotor order:", "".join(str(i + 1) for i in order))
                print("Plugboard:", pairs)
            elif choice == "5":
                ciphertext = input("Ciphertext: ")
                crib = input("Suspected plaintext: ")
                print("Candidate 0-based indices:",
                find_crib_positions(ciphertext, crib))
            elif choice == "6":
                break
            else:
                print("Choose 1 through 6")
        except ValueError as error:
            print("Error:", error)


if __name__ == "__main__":
    main()