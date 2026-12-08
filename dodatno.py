def poisci_meje(X_ucni):  # vsak stolpec meritev poišče minimum in maksimum učnih rož
    minimumi = []
    maksimumi = []

    for i in range(len(X_ucni[0])):
        stolpec = []

        for roza in X_ucni:
            stolpec.append(roza[i])

        minimumi.append(min(stolpec))
        maksimumi.append(max(stolpec))

    return minimumi, maksimumi



def normaliziraj(roza, minimumi, maksimumi):  # Pretvori meritve ene rože glede na minimum in maksimum učnih rož  0 - 1
    rezultat = []

    for i in range(len(roza)):
        razpon = maksimumi[i] - minimumi[i]

        if razpon == 0:
            vrednost = 0
        else:
            vrednost = (roza[i] - minimumi[i]) / razpon

        rezultat.append(vrednost)

    return rezultat


def normaliziraj_del(X_ucni, testni):
    # Meje izračunamo samo iz učnih rož.
    minimumi, maksimumi = poisci_meje(X_ucni)

    X_normalizirani = []

    testni_normalizirani = []

    for meritve in X_ucni:
        X_normalizirani.append(normaliziraj(meritve, minimumi, maksimumi))

    for meritve, razred in testni:

        # Iste meje uporabimo za testne rože in ohranimo njihov razred.
        nova_roza = normaliziraj(meritve, minimumi, maksimumi)
        testni_normalizirani.append((nova_roza, razred))

    return X_normalizirani, testni_normalizirani
