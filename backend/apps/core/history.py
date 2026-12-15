from django.db import models
from simple_history.models import HistoricalRecords


def oidc_history_user_setter(historical_instance, user):
    """
    Guarda el identificador externo de OLIMPO.
    """
    if user is not None:
        historical_instance.history_user_id = (
            getattr(user, "external_id", None)
        )


def oidc_history_user_getter(historical_instance):
    """
    Devuelve el identificador externo almacenado.
    """
    return historical_instance.history_user_id


class OIDCHistoricalRecords(HistoricalRecords):

    def __init__(self, *args, **kwargs):

        kwargs["history_user_id_field"] = models.CharField(
            max_length=255,
            null=True,
            blank=True,
        )

        kwargs["history_user_setter"] = oidc_history_user_setter
        kwargs["history_user_getter"] = oidc_history_user_getter

        super().__init__(*args, **kwargs)