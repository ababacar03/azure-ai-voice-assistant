
import os


def get_setting(name: str, default=None):
    """Récupère une configuration depuis Streamlit Secrets ou l'environnement."""

    try:
        import streamlit as st
        value = st.secrets.get(name)
        if value:
            return value
    except Exception:
        pass

    return os.getenv(name, default)


def get_required_setting(name: str) -> str:
    """Récupère une variable obligatoire."""

    value = get_setting(name)

    if not value:
        raise ValueError(f"Configuration manquante : {name}")

    return str(value)


def get_azure_token_provider(
    scope: str = "https://ai.azure.com/.default"
):
    """Gère l'authentification Azure en local et sur Streamlit Cloud."""

    from azure.identity import (
        ClientSecretCredential,
        DefaultAzureCredential,
        get_bearer_token_provider,
    )

    tenant_id = get_setting("AZURE_TENANT_ID")
    client_id = get_setting("AZURE_CLIENT_ID")
    client_secret = get_setting("AZURE_CLIENT_SECRET")

    if all([tenant_id, client_id, client_secret]):
        credential = ClientSecretCredential(
            tenant_id=tenant_id,
            client_id=client_id,
            client_secret=client_secret,
        )
    else:
        credential = DefaultAzureCredential()

    return get_bearer_token_provider(credential, scope)
