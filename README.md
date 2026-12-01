# 🎙️ Azure AI Voice Assistant

**Un assistant vocal intelligent pour automatiser le service client d'une entreprise grâce à l'intelligence artificielle.**

## 📌 Présentation du projet

Azure AI Voice Assistant est une application développée en Python qui permet aux clients d'interagir vocalement avec un assistant intelligent afin d'obtenir des réponses à leurs questions concernant les produits, les tarifs et les services d'une entreprise.

L'application combine plusieurs services Azure AI pour comprendre les demandes des utilisateurs, retrouver les informations pertinentes dans une base documentaire et générer des réponses contextualisées.

L'objectif est de faciliter l'accès à l'information et d'améliorer l'expérience client grâce à une interaction naturelle, à l'écrit comme à l'oral.

## 🎯 Cas d'utilisation

L'assistant est conçu pour répondre notamment aux demandes suivantes :

- 💰 **Tarifs et offres :** informations sur les prix et les différentes formules proposées.
- 📦 **Produits et services :** renseignements sur les offres de l'entreprise.
- 🚚 **Livraison :** délais et suivi des commandes.
- 💳 **Remboursements :** conditions et procédures de remboursement.
- 📞 **Service client :** demandes de contact et réclamations.
- 💬 **Questions générales :** informations relatives au fonctionnement de l'entreprise.

## ✨ Fonctionnalités principales

### 🎙️ Reconnaissance vocale
Conversion de la parole en texte grâce à Azure AI Speech (Speech-to-Text).

### 🧠 Analyse du langage naturel
Identification des intentions des utilisateurs, analyse du sentiment et extraction d'informations avec Azure AI Language.

### 🔎 Recherche augmentée par génération (RAG)
Mise en place d'une architecture RAG permettant de rechercher des informations pertinentes dans une base documentaire avant de générer une réponse.

Le système combine :
- Génération d'embeddings pour représenter les documents sous forme vectorielle.
- Recherche vectorielle avec Azure AI Search.
- Recherche hybride pour combiner recherche textuelle et vectorielle.
- Récupération du contexte pertinent pour enrichir les réponses.

### 🤖 Génération de réponses intelligentes
Utilisation d'Azure OpenAI pour produire des réponses contextualisées à partir des informations retrouvées.

### 🔊 Synthèse vocale
Conversion des réponses textuelles en parole grâce à Azure AI Speech (Text-to-Speech).

### 🖥️ Interface interactive
Interface utilisateur développée avec Streamlit permettant d'interagir avec l'assistant.

## 🏗️ Architecture du projet

Le fonctionnement général de l'application repose sur le pipeline suivant :

1. L'utilisateur formule une demande vocale.
2. Azure AI Speech convertit la demande en texte.
3. Azure AI Language analyse la demande et identifie son intention.
4. Le système RAG interroge Azure AI Search pour retrouver les informations pertinentes.
5. Azure OpenAI génère une réponse en utilisant le contexte récupéré.
6. Azure AI Speech transforme la réponse en audio.
7. L'application restitue la réponse à l'utilisateur.

## 🛠️ Technologies utilisées

| Catégorie | Technologies |
|---|---|
| Langage | Python |
| IA générative | Azure OpenAI |
| Reconnaissance vocale | Azure AI Speech |
| Synthèse vocale | Azure AI Speech |
| NLP | Azure AI Language |
| Recherche documentaire | Azure AI Search |
| Architecture IA | RAG, Embeddings, Vector Search, Hybrid Search |
| Interface | Streamlit |
| Authentification | Azure Identity |
| Tests | Pytest |
| Versioning | Git, GitHub |

## 📂 Structure du projet

```text
azure-ai-voice-assistant/
│
├── app/
│   ├── main.py
│   ├── interface.py
│   ├── config.py
│   │
│   ├── speech/
│   │   ├── speech_to_text.py
│   │   └── text_to_speech.py
│   │
│   ├── language/
│   │   └── ...
│   │
│   ├── rag/
│   │   ├── answer.py
│   │   ├── embeddings.py
│   │   └── search.py
│   │
│   └── ...
│
├── data/
│   ├── samples/
│   ├── output/
│   └── knowledge_base/
│
├── tests/
│   └── test_assistant.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation et configuration

### 1. Cloner le dépôt

```bash
git clone https://github.com/ababacar03/azure-ai-voice-assistant.git

cd azure-ai-voice-assistant
```

### 2. Créer un environnement virtuel

```bash
python -m venv .venv
```

Activation sous Windows :

```bash
.venv\Scripts\activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

Créer un fichier `.env` à la racine du projet en s'appuyant sur `.env.example`.

Exemple de configuration :

```env
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_DEPLOYMENT=
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-small

# Azure AI Search
AZURE_SEARCH_ENDPOINT=
AZURE_SEARCH_KEY=

# Azure AI Speech
AZURE_SPEECH_KEY=
AZURE_SPEECH_REGION=

# Azure AI Language
AZURE_LANGUAGE_ENDPOINT=
AZURE_LANGUAGE_KEY=
```

Les identifiants Azure doivent être renseignés avec les valeurs correspondant aux ressources créées dans Azure.

Pour l'authentification locale, le projet peut utiliser Azure Identity et DefaultAzureCredential. Sur Streamlit Community Cloud, l'authentification peut être configurée avec un service principal via les secrets de l'application.

**Important :** ne jamais publier les clés API, secrets ou identifiants dans le dépôt GitHub.

### 5. Lancer l'application

Pour lancer l'interface Streamlit :

```bash
streamlit run app/interface.py
```

Pour lancer la version interactive locale :

```bash
python -m app.main
```

## 🧪 Tests

Les tests automatisés sont exécutés avec Pytest :

```bash
pytest tests/test_assistant.py -v
```

## ☁️ Déploiement

L'application peut être hébergée sur **Streamlit Community Cloud**.

Le déploiement nécessite :
- Un dépôt GitHub contenant le projet.
- Les dépendances déclarées dans `requirements.txt`.
- La configuration des secrets Azure dans les paramètres de l'application Streamlit.

## 🚀 Perspectives d'amélioration

Plusieurs évolutions peuvent être envisagées :

- Gestion de conversations multi-tours plus avancée.
- Amélioration de la pertinence des réponses du système RAG.
- Évaluation automatique de la qualité des réponses générées.
- Extension de la base documentaire.
- Gestion de plusieurs entreprises et de leurs bases de connaissances respectives.
- Intégration d'un tableau de bord pour analyser les interactions clients.

## 👨‍💻 Auteur

**Ababacar NDIAYE**

Étudiant en Master Data et Intelligence Artificielle.

- GitHub : [@ababacar03](https://github.com/ababacar03)
- Portfolio : [Mon portfolio](https://ababacar03.github.io/my_portfolio/)

---

*Projet personnel réalisé dans le cadre de l'apprentissage et de la mise en pratique des technologies Azure AI et de l'intelligence artificielle générative.*