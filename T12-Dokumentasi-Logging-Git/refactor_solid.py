import logging
from abc import ABC, abstractmethod

# Konfigurasi logging
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s:%(name)s:%(message)s"
)

logger = logging.getLogger(__name__)


class IValidationRule(ABC):
    """Interface untuk semua aturan validasi registrasi mahasiswa.

    Setiap aturan validasi harus mengimplementasikan method validate.
    """

    @abstractmethod
    def validate(self, mahasiswa: dict, matkul: dict) -> tuple:
        """Memvalidasi data mahasiswa terhadap mata kuliah.

        Args:
            mahasiswa (dict): Data mahasiswa.
            matkul (dict): Data mata kuliah.

        Returns:
            tuple: (status_validasi (bool), pesan (str))
        """
        pass


class SksValidator(IValidationRule):
    """Validasi batas maksimum SKS mahasiswa."""

    def validate(self, mahasiswa: dict, matkul: dict) -> tuple:
        """Memastikan total SKS tidak melebihi batas maksimum.

        Args:
            mahasiswa (dict): Data mahasiswa.
            matkul (dict): Data mata kuliah.

        Returns:
            tuple: Hasil validasi dan pesan.
        """
        if mahasiswa["sks"] + matkul["sks"] > 24:
            logger.warning("Validasi SKS gagal: SKS melebihi batas")
            return False, "SKS melebihi batas"

        logger.info("Validasi SKS berhasil")
        return True, ""


class PrasyaratValidator(IValidationRule):
    """Validasi prasyarat mata kuliah."""

    def validate(self, mahasiswa: dict, matkul: dict) -> tuple:
        """Memastikan mahasiswa telah lulus mata kuliah prasyarat.

        Args:
            mahasiswa (dict): Data mahasiswa.
            matkul (dict): Data mata kuliah.

        Returns:
            tuple: Hasil validasi dan pesan.
        """
        if matkul["prasyarat"] not in mahasiswa["matkul_lulus"]:
            logger.warning("Validasi prasyarat gagal")
            return False, "Prasyarat belum terpenuhi"

        logger.info("Validasi prasyarat berhasil")
        return True, ""


class IpkValidator(IValidationRule):
    """Validasi IPK minimum mahasiswa."""

    def validate(self, mahasiswa: dict, matkul: dict) -> tuple:
        """Memastikan IPK mahasiswa memenuhi syarat.

        Args:
            mahasiswa (dict): Data mahasiswa.
            matkul (dict): Data mata kuliah.

        Returns:
            tuple: Hasil validasi dan pesan.
        """
        if mahasiswa["ipk"] < 3.15:
            logger.warning("Validasi IPK gagal")
            return False, "IPK tidak mencukupi"

        logger.info("Validasi IPK berhasil")
        return True, ""


class RegistrationService:
    """Service utama untuk proses validasi registrasi mahasiswa."""

    def __init__(self, validators: list):
        """Inisialisasi RegistrationService.

        Args:
            validators (list): Daftar rule validasi.
        """
        self.validators = validators

    def register(self, mahasiswa: dict, matkul: dict) -> tuple:
        """Menjalankan seluruh validasi registrasi.

        Args:
            mahasiswa (dict): Data mahasiswa.
            matkul (dict): Data mata kuliah.

        Returns:
            tuple: Status registrasi dan pesan hasil.
        """
        logger.info("Proses registrasi dimulai")

        for validator in self.validators:
            status, message = validator.validate(mahasiswa, matkul)
            if not status:
                logger.warning("Registrasi gagal: %s", message)
                return False, message

        logger.info("Registrasi berhasil dan valid")
        return True, "Registrasi valid"


if __name__ == "__main__":
    mahasiswa = {
        "nama": "Andi",
        "sks": 20,
        "ipk": 3.10,
        "matkul_lulus": ["IF101", "IF102"]
    }

    matkul = {
        "nama": "Struktur Data",
        "sks": 3,
        "prasyarat": "IF102"
    }

    validators = [
        SksValidator(),
        PrasyaratValidator(),
        IpkValidator()
    ]

    service = RegistrationService(validators)
    status, pesan = service.register(mahasiswa, matkul)

    logger.info("Hasil akhir: %s - %s", status, pesan)
