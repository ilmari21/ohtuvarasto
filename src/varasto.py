class Varasto:
    def __init__(self, tilavuus, alku_saldo = 0):
        self.tilavuus = self._aseta_tilavuus(tilavuus)
        self.saldo = self._aseta_alkusaldo(tilavuus, alku_saldo)

    @staticmethod
    def _aseta_tilavuus(tilavuus):
        if tilavuus > 0.0:
            return tilavuus
        return 0.0

    @staticmethod
    def _aseta_alkusaldo(tilavuus, alku_saldo):
        if alku_saldo < 0.0:
            return 0.0
        if alku_saldo <= tilavuus:
            return alku_saldo
        return tilavuus

    # huom: ominaisuus voidaan myös laskea.
    # Ei tarvita erillistä kenttää viela_tilaa tms.
    def paljonko_mahtuu(self):
        return self.tilavuus - self.saldo

    def lisaa_varastoon(self, maara):
        if not 0 <= maara <= self.paljonko_mahtuu():
            return False
        self.saldo = self.saldo + maara
        return True

    def ota_varastosta(self, maara):
        if not 0 <= maara <= self.saldo:
            return 0.0
        self.saldo = self.saldo - maara

        return maara

    def __str__(self):
        return f"saldo = {self.saldo}, vielä tilaa {self.paljonko_mahtuu()}"
