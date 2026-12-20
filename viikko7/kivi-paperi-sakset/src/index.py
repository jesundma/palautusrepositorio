from pelitehdas import luo_peli


def main():
    while True:
        print("Valitse pelataanko"
              "\n (a) Ihmistä vastaan"
              "\n (b) Tekoälyä vastaan"
              "\n (c) Parannettua tekoälyä vastaan"
              "\nMuilla valinnoilla lopetetaan"
              )

        peli = luo_peli(input())
        if peli is None:
            break

        print(
            "Peli loppuu, kun pelaaja saa vähintään kolme voittoa "
            "ja on vähintään kaksi voittoa vastustajaa edellä, "
            "tai kun tasapelejä on kymmenen. Tällöin enemmän voittoja saanut "
            "voittaa, ja tasavoitoilla molemmat häviävät."
        )
        peli.pelaa()


if __name__ == "__main__":
    main()
