def menu():
    while True:
        print("\n=== GestBiblio ===")
        print("0. Quitter")
        choix = input("Votre choix : ").strip()

        if choix == "0":
            print("Au revoir !")
            break
        print("Choix invalide.")


if __name__ == "__main__":
    menu()