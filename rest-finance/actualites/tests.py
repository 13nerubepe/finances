from rest_framework.test import APITestCase

from finance.models import User

from .models import Article, Source


class FiltreThemeTests(APITestCase):
    def setUp(self):
        user = User.objects.create_user(
            telephone="+237690000000",
            password="MotDePasse123!",
            nom="Test",
            prenom="Test",
            email="test@example.com",
        )
        self.client.force_authenticate(user)

        source = Source.objects.create(nom="Source test", url_flux="https://example.com/rss")
        Article.objects.create(source=source, titre="Bitcoin", lien="https://example.com/1", themes=["Cryptomonnaies"])
        Article.objects.create(source=source, titre="Inflation", lien="https://example.com/2", themes=["Économie"])

    def test_filtre_par_theme(self):
        reponse = self.client.get("/api/actualites/", {"theme": "Économie"})
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual([a["titre"] for a in reponse.data], ["Inflation"])

    def test_theme_inconnu(self):
        reponse = self.client.get("/api/actualites/", {"theme": "Inconnu"})
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(reponse.data, [])
