# ComfyUI Zonos2 TTS

Nœuds ComfyUI natifs, sans serveur HTTP séparé, pour **Zyphra/ZONOS2** : génération TTS et clonage vocal audio-only.

Ce projet garde une UX propre dans ComfyUI et installe un backend PyTorch natif séparé pour l'inférence ZONOS2.

> Utilise uniquement ta propre voix ou une voix avec autorisation explicite. Indique que l'audio généré est synthétique.

## Points forts

- Workflow ComfyUI natif, sans serveur HTTP séparé.
- Génération TTS et clonage vocal audio-only.
- Nœud Setup pour installer et diagnostiquer le backend.
- Fallback attention Windows via PyTorch SDPA.
- Nœud de nettoyage léger pour les références audio.
- Presets de conditionnement guidés + mode manuel avancé.
- Aucun poids modèle, aucune voix personnelle et aucun audio généré dans le dépôt.

## Fonctionnement

Ce n’est pas une intégration via serveur HTTP. Le backend natif est importé dans le même processus Python que ComfyUI.

```text
ComfyUI
  ↓ import Python
ComfyUI-Zonos2-TTS
  ↓ import Python
backend/Zonos2_TTS-ComfyUI
  ↓
ZONOS2 chargé en VRAM
```

Le dossier `backend/Zonos2_TTS-ComfyUI` contient le moteur PyTorch natif utilisé par les nœuds. Il est installé séparément par le nœud `Zonos2 TTS Setup` ou par les scripts fournis.

## Nœuds

| Nœud | Rôle |
|---|---|
| `Zonos2 TTS Setup` | Vérifier/installer le backend natif et les dépendances légères. |
| `Zonos2 TTS Load Model` | Charger ZONOS2 et choisir dtype/modèle/attention. |
| `Zonos2 TTS Generate` | Générer une voix sans référence audio. |
| `Zonos2 TTS Voice Clone` | Générer une voix à partir d'une référence audio. |
| `Zonos2 TTS Clean Reference Audio` | Nettoyage DSP léger pour la référence. |
| `Zonos2 TTS Diagnostics` | Diagnostic environnement/backend/modèles. |
| `Zonos2 TTS Free Memory` | Décharger ZONOS2 de la mémoire. |
| `Zonos2 TTS Startup Status` | Vérification rapide sous forme de nœud. |

## Installation

Dans `ComfyUI/custom_nodes` :

```bash
git clone https://github.com/arthoriouss/ComfyUI-Zonos2-TTS.git
```

Puis, au choix :

### Option A — depuis ComfyUI

1. Lance ComfyUI.
2. Ajoute `Zonos2 TTS Setup`.
3. Mets `action` sur :

```text
Install/update backend + dependencies
```

4. Lance la queue une fois.
5. Redémarre complètement ComfyUI.

### Option B — script Windows portable

Depuis le dossier `ComfyUI-Zonos2-TTS` :

```bat
install_portable_windows.bat
```

### Option C — Linux / venv

Depuis le dossier `ComfyUI-Zonos2-TTS` :

```bash
python install.py --backend native
```

L'installateur ne remplace pas volontairement `torch`, `torchaudio` ou `transformers` de ComfyUI.

## Backend absent

Si ComfyUI affiche :

```text
Native ZONOS2 backend not found
```

lance le nœud `Zonos2 TTS Setup` avec :

```text
Install/update backend + dependencies
```

puis redémarre ComfyUI.

Alternative Windows : arrête ComfyUI puis lance :

```bat
install_backend_windows.bat
```

Les deux méthodes installent le backend `Saganaki22/Zonos2_TTS-ComfyUI` dans :

```text
backend/Zonos2_TTS-ComfyUI
```

sans remplacer la stack Torch/CUDA de ComfyUI.

## Workflow clonage vocal

```text
Load Audio
    ↓
Zonos2 TTS Clean Reference Audio
    ↓ clean_audio
Zonos2 TTS Voice Clone
    ↑ zonos2_model
Zonos2 TTS Load Model

Zonos2 TTS Voice Clone
    ↓ audio
Preview Audio
```

Référence recommandée :

- 5 à 30 secondes ;
- une seule personne ;
- sans musique ;
- peu de réverbération ;
- bruit de fond minimal ;
- même langue/accent que la sortie souhaitée si possible.

## Workflow TTS simple

```text
Zonos2 TTS Load Model
    ↓ zonos2_model
Zonos2 TTS Generate
    ↓ audio
Preview Audio
```

`Zonos2 TTS Generate` génère sans référence vocale. Il ne fait pas de clonage vocal et ne sélectionne pas une bibliothèque de voix nommées. Pour obtenir une voix précise et stable, utilise `Zonos2 TTS Voice Clone` avec une référence audio.

## Modèles

Le backend natif gère les assets sous :

```text
ComfyUI/models/zonos2/
├── zonos2-bf16.safetensors
├── zonos2-fp8-mixed.safetensors
├── dac_44khz/
└── speaker_encoder/
```

Si ta VRAM est limitée, commence avec le modèle FP8 mixed. Si tu as assez de VRAM, teste BF16.

## Paramètres de voix

ZONOS2 utilise des **buckets de conditionnement** pour certains paramètres acoustiques. Cela signifie que les champs comme `speaking_rate`, `loudness_lufs`, `estimated_snr`, `maximum_pause`, `estimated_bandlimit_hz`, `leading_silence` et `trailing_silence` représentent volontairement des plages, pas des valeurs numériques libres.

La v1.2 ajoute `conditioning_preset` :

- `Manual advanced buckets` : utilise les buckets choisis manuellement.
- `Faithful clean clone — recommended` : clonage fidèle propre.
- `Stable clean output — fewer artifacts` : sortie plus stable.
- `Expressive natural voice` : rendu plus vivant.
- `Narration slow and posed` : voix plus lente et posée.
- `Phone / compressed reference` : référence téléphonique ou compressée.

Si `conditioning_preset` est différent de `Manual advanced buckets`, les champs avancés sont ignorés. C’est volontaire : un preset doit produire un comportement clair et reproductible.

Pour contrôler manuellement `speaking_rate`, `loudness_lufs`, `estimated_snr`, `maximum_pause`, `estimated_bandlimit_hz`, `leading_silence` et `trailing_silence`, mets :

```text
conditioning_preset = Manual advanced buckets
```

Le choix le plus sûr est de garder les **plages guidées** : elles correspondent au backend natif, évitent des valeurs incohérentes, et restent plus simples pour les utilisateurs. Les utilisateurs avancés peuvent quand même utiliser `Manual advanced buckets`.

Réglage conseillé pour commencer en clonage :

```text
conditioning_preset = Faithful clean clone — recommended
accurate_mode = true
temperature = 1.00 à 1.15
top_k = 80 à 106
min_p = 0.18 à 0.20
top_p = 0.0
```

Pour un rendu plus expressif :

```text
conditioning_preset = Expressive natural voice
accurate_mode = false
temperature = 1.10 à 1.25
top_k = 106
min_p = 0.18
top_p = 0.0
```

## Note sur le backend attention

Sous ComfyUI portable Windows, `auto` utilise PyTorch SDPA. Cela évite les wheels FlashAttention facultatives et empêche le crash lorsque le backend natif tente d’appeler `flash_attn_func` alors qu’il n’est pas installé.

Utilise `flash_attention` uniquement si ton environnement possède vraiment une installation FlashAttention compatible.

## Libérer la mémoire

`Zonos2 TTS Free Memory` sert à décharger ZONOS2 de la VRAM/RAM après génération.

Tu peux l’utiliser seul quand tu as fini avec ZONOS2 et que tu veux repasser à un autre workflow lourd, comme SDXL, Flux, vidéo ou un autre modèle TTS.

## Développement et CI

Le workflow GitHub Actions exécute volontairement des tests légers sans installer Torch, ComfyUI, les poids modèles ou le backend natif. Les imports nécessaires seulement au runtime sont protégés pour permettre de valider le packaging et la logique utilitaire dans un environnement Python propre.

Vérifications locales :

```bash
python -m compileall -q .
python -m pytest -q
```

## Publication ComfyUI Registry

Avant de publier dans le ComfyUI Registry / ComfyUI Manager, complète `pyproject.toml` :

```toml
[tool.comfy]
PublisherId = "your-publisher-id"
DisplayName = "Zonos2 TTS"
```

Le `PublisherId` doit être créé par le mainteneur du dépôt.

## Licence et crédits

Ce projet est un wrapper ComfyUI. Il n’inclut pas les poids ZONOS2, ni des voix personnelles, ni des fichiers audio.

Consulte :

- `LICENSE`
- `NOTICE.md`
- `THIRD_PARTY_NOTICES.md`
- `RESPONSIBLE_USE.md`
