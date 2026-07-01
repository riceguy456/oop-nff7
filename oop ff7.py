import random
import sys
import time

# -----------------------------
# Utility
# -----------------------------
def say(text, delay=0.02):
    for c in text:
        print(c, end="", flush=True)
        time.sleep(delay)
    print()


# -----------------------------
# Item
# -----------------------------
class Item:
    def __init__(self, name, heal=0, price=0):
        self.name = name
        self.heal = heal
        self.price = price


# -----------------------------
# Player
# -----------------------------
class Player:
    def __init__(self, name):
        self.name = name
        self.level = 1
        self.xp = 0
        self.xp_next = 30

        self.max_hp = 80
        self.hp = 80
        self.atk = 18
        self.defense = 5
        self.gil = 100

        self.inventory = {"Potion": 3}
        self.weapon = "Rusty Sword"
        self.armor = "Worn Jacket"

        self.weapon_bonus = {"Rusty Sword": 0, "Iron Blade": 4}
        self.armor_bonus = {"Worn Jacket": 0, "Iron Armor": 3}

    def attack_value(self):
        return self.atk + self.weapon_bonus[self.weapon]

    def defense_value(self):
        return self.defense + self.armor_bonus[self.armor]

    def heal(self, item_name):
        if item_name not in self.inventory or self.inventory[item_name] <= 0:
            say("You don't have that item.")
            return

        if item_name == "Potion":
            heal_amt = random.randint(20, 30)
            self.hp = min(self.max_hp, self.hp + heal_amt)
            say(f"You healed {heal_amt} HP.")
            self.inventory[item_name] -= 1

    def gain_xp(self, amount):
        self.xp += amount
        say(f"+{amount} XP")

        while self.xp >= self.xp_next:
            self.xp -= self.xp_next
            self.level += 1
            self.xp_next = int(self.xp_next * 1.4)

            self.max_hp += 15
            self.atk += 3
            self.defense += 2
            self.hp = self.max_hp

            say(f"*** LEVEL UP! Lv {self.level}! ***")


# -----------------------------
# Enemy
# -----------------------------
class Enemy:
    def __init__(self, name, hp, atk, defense, xp_reward, gil_reward):
        self.name = name
        self.hp = hp
        self.atk = atk
        self.defense = defense
        self.xp_reward = xp_reward
        self.gil_reward = gil_reward


# -----------------------------
# Shop
# -----------------------------
class Shop:
    def __init__(self, inventory):
        self.inventory = inventory  # {item_name: price}

    def open(self, player):
        say("\nShop:")
        for item, price in self.inventory.items():
            print(f"{item}: {price} Gil")

        choice = input("Buy what? ").title()
        if choice in self.inventory and player.gil >= self.inventory[choice]:
            player.gil -= self.inventory[choice]

            # Items
            if choice == "Potion":
                player.inventory["Potion"] = player.inventory.get("Potion", 0) + 1
                say("You bought a Potion.")

            # Weapons
            elif choice in player.weapon_bonus:
                player.weapon = choice
                say(f"You equipped {choice}.")

            # Armor
            elif choice in player.armor_bonus:
                player.armor = choice
                say(f"You equipped {choice}.")
        else:
            say("Can't buy that.")


# -----------------------------
# Game Engine
# -----------------------------
class Game:
    def __init__(self):
        self.player = None

        self.enemies = [
            Enemy("Street Thug", 60, 10, 2, 20, 15),
            Enemy("Bio-Drone", 90, 14, 3, 30, 30),
            Enemy("Shinra Guardian-07", 120, 16, 4, 40, 50)
        ]

        self.item_shop = Shop({"Potion": 20})
        self.weapon_shop = Shop({"Iron Blade": 120})
        self.armor_shop = Shop({"Iron Armor": 100})

    def intro(self):
        say("=== Not the Final Fantasy VII — OOP Edition ===")
        name = input("Your name: ") or "Cloud-ish"
        self.player = Player(name)

    def battle(self, enemy):
        say(f"\nA {enemy.name} appears!")

        while self.player.hp > 0 and enemy.hp > 0:
            print(f"\n{self.player.name} Lv{self.player.level} HP:{self.player.hp}/{self.player.max_hp}")
            print(f"{enemy.name} HP:{enemy.hp}")
            print("1) Attack  2) Limit  3) Item  4) Defend  5) Run")

            choice = input("> ")

            # Player turn
            if choice == "1":
                dmg = max(0, self.player.attack_value() - enemy.defense)
                enemy.hp -= dmg
                say(f"You hit for {dmg}.")

            elif choice == "2":
                if self.player.hp <= self.player.max_hp * 0.35:
                    dmg = max(0, self.player.attack_value() * 2 - enemy.defense)
                    enemy.hp -= dmg
                    say(f"LIMIT BREAK! {dmg} dmg!")
                else:
                    say("Not desperate enough.")

            elif choice == "3":
                self.player.heal("Potion")

            elif choice == "4":
                defend_bonus = self.player.defense_value() + 6
            else:
                defend_bonus = self.player.defense_value()

            if choice == "5" and random.random() < 0.4:
                say("You escaped.")
                return

            # Enemy turn
            if enemy.hp > 0:
                dmg = max(0, enemy.atk - defend_bonus)
                self.player.hp -= dmg
                say(f"Enemy hits for {dmg}.")

        # Battle result
        if self.player.hp <= 0:
            say("You died.")
            sys.exit()
        else:
            say("Victory!")
            self.player.gain_xp(enemy.xp_reward)
            self.player.gil += enemy.gil_reward
            say(f"+{enemy.gil_reward} Gil")

    def town(self):
        while True:
            say("\nTown:")
            print("1) Item Shop\n2) Weapon Shop\n3) Armor Shop\n4) Explore\n5) Boss\n6) Quit")
            c = input("> ")

            if c == "1":
                self.item_shop.open(self.player)
            elif c == "2":
                self.weapon_shop.open(self.player)
            elif c == "3":
                self.armor_shop.open(self.player)
            elif c == "4":
                self.battle(random.choice(self.enemies[:-1]))
            elif c == "5":
                self.battle(self.enemies[-1])
            elif c == "6":
                say("Goodbye.")
                sys.exit()
            else:
                say("Invalid.")

    def run(self):
        self.intro()
        self.town()


# -----------------------------
# Start Game
# -----------------------------
Game().run()