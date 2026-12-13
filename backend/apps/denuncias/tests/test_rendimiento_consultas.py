
from django.contrib.auth import get_user_model
from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APITestCase

from apps.core.tests.factories import documento_unico
from apps.denuncias.models import Denuncia, SeguimientoDenuncia

Usuario = get_user_model()


class RendimientoConsultasTests(APITestCase):

    def setUp(self):
        self.profesional = Usuario.objects.create_user(
            email="rendimiento-profesional@test.dev",
            password="Prof123*",
            nombre_completo="Profesional Prueba",
            documento=documento_unico(),
            role="PROFESIONAL",
        )

        self.denunciante = Usuario.objects.create_user(
            email="rendimiento-usuario@test.dev",
            password="Usuario123*",
            nombre_completo="Usuario Prueba",
            documento=documento_unico(),
            role="USUARIO",
        )

        for i in range(10):
            denuncia = Denuncia.objects.create(
                denunciante=self.denunciante,
                modalidad="PUBLICA",
                tipo_situacion="ACOSO",
                descripcion=f"Descripción de prueba número {i}",
                profesional_asignado=self.profesional,
                estado="EN_PROCESO",
            )

            for j in range(3):
                SeguimientoDenuncia.objects.create(
                    denuncia=denuncia,
                    autor=self.profesional,
                    estado_anterior="PENDIENTE",
                    estado_nuevo="EN_PROCESO",
                    observacion=f"Seguimiento de prueba {j}",
                )

        self.client.force_authenticate(user=self.profesional)
    def test_medicion_consultas(self):
        with CaptureQueriesContext(connection) as consultas:
            respuesta = self.client.get(
                "/api/denuncias/profesional/"
            )

            self.assertEqual(respuesta.status_code, 200)

            # Verificar que se devuelven las 10 denuncias.
            denuncias = respuesta.data["results"]
            self.assertEqual(len(denuncias), 10)

            # Verificar que cada denuncia conserva
            # sus 3 seguimientos y el nombre del autor.
            for denuncia in denuncias:
                seguimientos = denuncia["seguimientos"]
                self.assertEqual(len(seguimientos), 3)

                for seguimiento in seguimientos:
                    self.assertEqual(
                        seguimiento["autor_nombre"],
                        "Profesional Prueba"
                    )

        print(
            f"\nCONSULTAS SQL EJECUTADAS: {len(consultas)}"
        )