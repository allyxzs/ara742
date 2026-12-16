# AVISO: fixtures FICTÍCIAS montadas por concatenação em runtime.
# Nenhuma credencial real neste repositório; chave real vazada = revogar já.
import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from scanner_segredos.core import (entropia_shannon, escanear, grafico_svg,
                                   mascarar, relatorio_demo, resumo_texto)
from scanner_segredos.server import criar_servidor
from scanner_segredos.web import pagina_html


class TestEntropiaEMascara(unittest.TestCase):
    def test_entropia(self):
        self.assertLess(entropia_shannon("aaaaaaaa"), 0.1)
        self.assertGreater(entropia_shannon("X9!" + "kQ2#mZ" + "8$pL4&vR7"), 3.5)

    def test_mascara(self):
        self.assertEqual(mascarar("AKIAEXEMPL" + "O123456789"), "AKIA••••89")
        self.assertEqual(mascarar("curto"), "••••")


class TestPadroes(unittest.TestCase):
    def test_aws_e_github(self):
        rel = escanear("AWS_ACCESS_KEY_ID=AKIAEXEMPL" + "O123456789\n"
                       "GITHUB_TOKEN=ghp_EXEMPLO" + "ficticio1" + "234567890abcdEFGHIJK")
        tipos = {a["tipo"] for a in rel["achados"]}
        self.assertEqual(tipos, {"aws-access-key", "github-token"})
        self.assertEqual(rel["veredito"], "bloquear commit")

    def test_chave_privada_e_stripe(self):
        rel = escanear("-----BEGIN PR" + "IVATE KEY-----\nsk_live_EXEMPLOf" + "icticio1234567890")
        self.assertEqual({a["tipo"] for a in rel["achados"]},
                         {"chave-privada", "stripe-secret"})

    def test_valor_nunca_aparece(self):
        rel = escanear("DB_PASSWORD=X9!" + "kQ2#mZ" + "8$pL4&vR7")
        self.assertNotIn("X9!" + "kQ2", json.dumps(rel))
        self.assertEqual(rel["achados"][0]["tipo"], "segredo-generico")

    def test_placeholder_ignorado(self):
        rel = escanear("SENHA=troque-esta-senha\nAPI_KEY=${MINHA_CHAVE}\n"
                       "password = os.environ['SENHA']")
        self.assertEqual(rel["total"], 0)
        self.assertGreaterEqual(rel["ignorados"], 1)
        self.assertEqual(rel["veredito"], "liberar commit")

    def test_senha_fraca_nao_dispara_generico(self):
        rel = escanear("password=banana123")
        self.assertEqual(rel["total"], 0)

    def test_url_com_senha(self):
        rel = escanear("DATABASE_URL=postgres://app:S3n" + "h4Forte!@db.interno:5432/app")
        self.assertIn("url-com-senha", {a["tipo"] for a in rel["achados"]})

    def test_sem_duplicar_especifico_e_generico(self):
        rel = escanear("api_key=sk_live_EXEMPLOf" + "icticio1234567890")
        self.assertEqual(rel["total"], 1)
        self.assertEqual(rel["achados"][0]["tipo"], "stripe-secret")


class TestDemoEGrafico(unittest.TestCase):
    def test_demo_deterministica(self):
        a, b = relatorio_demo(), relatorio_demo()
        self.assertEqual(resumo_texto(a), resumo_texto(b))
        self.assertEqual(a["total"], 5)
        self.assertEqual(a["veredito"], "bloquear commit")

    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("github-token", grafico_svg())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.read().decode()

    def test_health(self):
        corpo = json.loads(self._get("/api/health"))
        self.assertEqual(corpo, {"ok": True, "agente": "ara742",
                                 "versao": "1.0.1", "porta": 7420})

    def test_pagina_portal(self):
        self.assertIn("portal detector de metais", pagina_html())
        self.assertIn("DETECTOR DE SEGREDOS", self._get("/"))

    def test_demo_e_post(self):
        demo = json.loads(self._get("/api/demo"))
        self.assertEqual(demo["total"], 5)
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/escanear",
            data=json.dumps({"texto": "x = 'limpo'"}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            rel = json.loads(r.read().decode())
        self.assertEqual(rel["veredito"], "liberar commit")


if __name__ == "__main__":
    unittest.main()
