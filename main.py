import csv
from pathlib import Path
import random

from dodatno import normaliziraj_del

class KNN:
    def __init__(self, k, razdalja):  # shrani število sosedov in izbrani način izračuna razdalje
        self.k = k
        self.razdalja = razdalja

    def fit(self, X, y):   #hrani ucne meritve
        self.X = X
        self.y = y

    def manhattanska_razdalja(self, prva, druga):   # racunamo razlike med podatki
        vsota = 0

        # abs odstrani predznak
        for i in range(len(prva)):
            vsota += abs(prva[i] - druga[i])

        return vsota

    def evklidska_razdalja(self, prva, druga):  # razliko podamo se pod kvadrat ^2 ter nato se korenimo za kvadratni koren Pitagorov
        vsota = 0

        for i in range(len(prva)):
            vsota += (prva[i] - druga[i]) ** 2

        return vsota ** 0.5

    def izracunaj_razdaljo(self, prva, druga):  #izbira razdalje ter izracun gelde izbire
        if self.razdalja == "evklidska":
            return self.evklidska_razdalja(prva, druga)
        elif self.razdalja == "manhattanska":
            return self.manhattanska_razdalja(prva, druga)
        else:
            raise ValueError("Neznan način izračuna razdalje.")

    def predict(self, nova_roza):    # iz meritev podatkov napovemo vrsto roze
        razdalje = []

        # razdalja vsake roze
        for i in range(len(self.X)):
            razdalja = self.izracunaj_razdaljo(nova_roza, self.X[i])
            razred = self.y[i]

            razdalje.append((razdalja, razred))

        # uredi ter izberi najbljizjo od najmanjse do najvecje
        razdalje.sort(key=lambda par: par[0])
        sosedi = razdalje[:self.k]


        glasovi = {}

# Prešteje glasove po razredih med izbranimi sosedi
        for razdalja, razred in sosedi:
            if razred not in glasovi:
                glasovi[razred] = 0

            glasovi[razred] += 1

        return max(glasovi, key=glasovi.get)

def pripravi_dele(X, y):  # razdeli podatke na 10 skupin po 15 podatkov
    podatki = list(zip(X, y))  # poveze meritve vsake roze z njenim razredom in meritvami

    random.Random(42).shuffle(podatki)  # premesa pare


    velikost = len(podatki) // 10
    deli = []

    for i in range(10):
        zacetek = i * velikost
        konec = zacetek + velikost

        deli.append(podatki[zacetek:konec])

    return deli


def precna_validacija(X, y, model, normalizacija=False):
    deli = pripravi_dele(X, y)  # dobimo 10 delov
    natancnosti = []

    for i in range(10):  # 10 ponovitem z tem da 1 je testan
        testni = deli[i]
        ucni = []

        for j in range(10):   # porazdeli 1 skupino testno druge pa ucne
            if j != i:
                ucni.extend(deli[j])

        X_ucni = []
        y_ucni = []

        for meritve, razred in ucni:
            X_ucni.append(meritve)
            y_ucni.append(razred)

        if normalizacija:
            X_ucni, testni = normaliziraj_del(X_ucni, testni)

        model.fit(X_ucni, y_ucni)

        pravilni = 0

        for meritve, pravi_razred in testni:
            napoved = model.predict(meritve)  # poklicemo predirct da tistega z najvec ponovitmai oz najveckrat ponovljen vcvet

            if napoved == pravi_razred:  # dobimo natacnost

                pravilni += 1

        natancnost = pravilni / len(testni)
        natancnosti.append(natancnost)



    return sum(natancnosti) / len(natancnosti)




def shrani_rezultate(rezultati, ime_datoteke):  # v csv
    pot = Path(__file__).parent / ime_datoteke

    with open(pot, "w", newline="", encoding="utf-8-sig") as datoteka:
        pisec = csv.writer(datoteka, delimiter=";")

        pisec.writerow(["k", "razdalja", "natancnost_odstotek"])

        for k, razdalja, natancnost in rezultati:
            pisec.writerow([k, razdalja, round(natancnost * 100, 2)])

X = []
y = []

pot = Path(__file__).parent / "Iris.csv"

with open(pot, encoding="utf-8") as datoteka:
    bralnik = csv.reader(datoteka)
    next(bralnik)

    for vrstica in bralnik:
        meritve = [
            float(vrstica[1]),
            float(vrstica[2]),
            float(vrstica[3]),
            float(vrstica[4])
        ]

        X.append(meritve)
        y.append(vrstica[5])



def preizkusi_modele(X, y, ime_datoteke, normalizacija=False):
    rezultati = []

    for razdalja in ["evklidska", "manhattanska"]:
        for k in range(1, 9):
            model = KNN(k, razdalja)

            natancnost = precna_validacija(X, y, model, normalizacija)

            rezultati.append((k, razdalja, natancnost))

            print(k, razdalja, round(natancnost * 100, 2), "%")

    najboljsi = max(rezultati, key=lambda rezultat: rezultat[2])

    print("Najboljši rezultat:")
    print("Število sosedov:", najboljsi[0])
    print("Razdalja:", najboljsi[1])
    print("Natančnost:", round(najboljsi[2] * 100, 2), "%")

    shrani_rezultate(rezultati, ime_datoteke)
    print("Rezultati so shranjeni v:", ime_datoteke)


if __name__ == "__main__":
    print("REZULTATI BREZ NORMALIZACIJE")
    preizkusi_modele(X, y, "rezultati_osnovni.csv")

    print("\nREZULTATI Z MIN-MAX NORMALIZACIJO")
    preizkusi_modele(X, y, "rezultati_normalizirani.csv", normalizacija=True)
