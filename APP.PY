import os
from dotenv import load_dotenv
load_dotenv()
print(os.getenv("GEMINI_API_KEY"))
from google import genai
client = genai.Client(api_key="AQ.Ab8RN6JeqccyfNGF_DG0gEdbnnFENHCc9_nIgEK4a8iYKKBjMA")
from PIL import Image
from google.genai import types
import asyncio
import pytesseract
import tempfile
import threading
import uuid
import requests
import speech_recognition as sr
import flet as ft

try:
    import PIL.Image
    
    HAS_OCR = True
except ImportError:
    HAS_OCR = False

try:
    import edge_tts
    import pygame
    HAS_EDGE_TTS = True
except ImportError:
    HAS_EDGE_TTS = False

try:
     from pygame import mixer

     HAS_PYGAME = True
except ImportError:
    HAS_PYGAME = False     
try:
    import pyttsx3
    HAS_PYTTSX3 = True
except ImportError:
    HAS_PYTTSX3 = False

try:
    import google as genai
    
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

try:
    import pytesseract
    from PIL import Image
    HAS_OCR = True
except ImportError:
    HAS_OCR = False

# Inicializa o cliente com sua chave de API


interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="Explain how AI works in a few words"
)

print(interaction.output_text)
   
audio_lock = threading.Lock()
fluxo_lock = threading.Lock()
ORIGEM_PADRAO = "Centro, Cuiabá, MT"


# ==========================================
# MÓDULO DE VOZ (TTS COM FALLBACK)
# ==========================================
async def _gerar_e_tocar_edge_tts(texto: str, voz: str = "pt-BR-FranciscaNeural") -> None:
    caminho_mp3 = os.path.join(tempfile.gettempdir(), f"peikes_{uuid.uuid4().hex}.mp3")
    try:
        comunicacao = edge_tts.Communicate(texto, voz)
        await comunicacao.save(caminho_mp3)

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        pygame.mixer.music.load(caminho_mp3)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)

        pygame.mixer.music.unload()
    finally:
        if os.path.exists(caminho_mp3):
            try:
                os.remove(caminho_mp3)
            except OSError:
                pass


def falar_texto(texto: str) -> None:
    if not texto:
        return

    with audio_lock:
        if HAS_EDGE_TTS:
            try:
                asyncio.run(_gerar_e_tocar_edge_tts(texto))
                return
            except Exception:
                pass

        if HAS_PYTTSX3:
            try:
                engine = pyttsx3.init()
                engine.setProperty("rate", 175)
                engine.say(texto)
                engine.runAndWait()
                return
            except Exception:
                pass

        print(f"[VOZ]: {texto}")


# ==========================================
# MÓDULO DE ESCUTA (STT)
# ==========================================
def ouvir_microfone(tempo_limite: int = 8) -> str | None:
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.6)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=tempo_limite)
        texto = recognizer.recognize_google(audio, language="pt-BR")
        return texto.strip()
    except sr.WaitTimeoutError:
        return None
    except sr.UnknownValueError:
        return None
    except sr.RequestError as e:
        print(f"Erro de conexão no reconhecimento de voz: {e}")
        return None
    except Exception as e:
        print(f"Erro no microfone: {e}")
        return None


# ==========================================
# MÓDULO IA (GEMINI)
# ==========================================
def consultar_gemini(pergunta: str) -> str:
    if not HAS_GENAI or not GEMINI_API_KEY or modelo_ia is None:
        return (
            "Modo offline ou chave GEMINI_API_KEY não configurada. "
            "Você ainda pode usar a leitura de documentos e OCR local sem internet."
        )
    try:
        prompt = (
            "Você é o Peikes, um assistente de acessibilidade para pessoas com deficiência visual. "
            "Responda de forma clara, direta, objetiva e natural para ser ouvida em voz alta.\n\n"
            f"Pergunta do usuário: {pergunta}"
        )
        resposta = modelo_ia.generate_content(prompt)
        return (resposta.text or "Não obtive resposta no momento.").strip()
    except Exception as e:
        return (
            "Não foi possível acessar a inteligência artificial agora. "
            "Verifique sua conexão com a internet ou use os recursos locais."
        )


# ==========================================
# MÓDULO DE ROTAS (NOMINATIM + OSRM)
# ==========================================
def _geocodificar_endereco(endereco: str, headers: dict) -> tuple[float, float] | None:
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": endereco, "format": "json", "limit": 1}
    res = requests.get(url, params=params, headers=headers, timeout=10)
    res.raise_for_status()
    dados = res.json()
    if not dados:
        return None
    return float(dados[0]["lat"]), float(dados[0]["lon"])


def buscar_rota_gratuita(origem_texto: str, destino_texto: str, modo: str = "driving") -> str:
    if not origem_texto or not destino_texto:
        return "É necessário informar origem e destino para traçar a rota."

    headers = {"User-Agent": "PeikesAcessibilidade/1.0 (contato@peikes.local)"}
    try:
        origem_coords = _geocodificar_endereco(origem_texto, headers)
        if not origem_coords:
            return f"Não encontrei o endereço de origem: {origem_texto}."

        destino_coords = _geocodificar_endereco(destino_texto, headers)
        if not destino_coords:
            return f"Não encontrei o endereço de destino: {destino_texto}."

        lat1, lon1 = origem_coords
        lat2, lon2 = destino_coords

        perfil = "foot" if modo == "foot" else "driving"
        rota_url = f"https://router.project-osrm.org/route/v1/{perfil}/{lon1},{lat1};{lon2},{lat2}"
        rota_res = requests.get(
            rota_url,
            params={"overview": "false", "steps": "false"},
            headers=headers,
            timeout=10,
        )
        rota_res.raise_for_status()
        rota_data = rota_res.json()

        if rota_data.get("code") != "Ok" or not rota_data.get("routes"):
            return "Não foi possível calcular a rota entre os endereços informados."

        rota = rota_data["routes"][0]
        distancia_km = rota["distance"] / 1000.0
        duracao_min = max(1, round(rota["duration"] / 60.0))

        return (
            f"Rota de {origem_texto} até {destino_texto}: "
            f"distância aproximada de {distancia_km:.1f} quilômetros, "
            f"com tempo estimado de {duracao_min} minutos."
        )
    except Exception as e:
        return f"Erro ao buscar a rota. Verifique sua conexão com a internet. ({e})"


# ==========================================
# MÓDULO DE LEITURA / OCR OFFLINE
# ==========================================
def ler_documento_offline(caminho_arquivo: str) -> str:
    if not caminho_arquivo or not os.path.exists(caminho_arquivo):
        return "Arquivo não encontrado para leitura."

    ext = os.path.splitext(caminho_arquivo)[1].lower()

    if ext == ".txt":
        with open(caminho_arquivo, "r", encoding="utf-8", errors="ignore") as f:
            conteudo = f.read().strip()
        return conteudo if conteudo else "O arquivo de texto está vazio."

    if ext == ".pdf" and HAS_FITZ:
        doc = fitz.open(caminho_arquivo)
        partes = []
        for pagina in doc:
            texto_pag = pagina.get_text("text").strip()
            if texto_pag:
                partes.append(texto_pag)
            elif HAS_OCR:
                pix = pagina.get_pixmap(dpi=150)
                img_path = os.path.join(tempfile.gettempdir(), f"peikes_ocr_{uuid.uuid4().hex}.png")
                try:
                    pix.save(img_path)
                    texto_ocr = pytesseract.image_to_string(Image.open(img_path), lang="por").strip()
                    if texto_ocr:
                        partes.append(texto_ocr)
                finally:
                    if os.path.exists(img_path):
                        try:
                            os.remove(img_path)
                        except OSError:
                            pass
        doc.close()
        texto_final = "\n".join(partes).strip()
        return texto_final if texto_final else "Não foi possível extrair texto do PDF."

    if ext in {".png", ".jpg", ".jpeg", ".bmp", ".webp"} and HAS_OCR:
        texto_img = pytesseract.image_to_string(Image.open(caminho_arquivo), lang="por").strip()
        return texto_img if texto_img else "Nenhum texto identificado na imagem."

    return "Formato não suportado ou dependências de OCR/PDF não instaladas."


# ==========================================
# INTERFACE FLET (ALTO CONTRASTE + THREADS)
# ==========================================
def main(page: ft.Page) -> None:
    page.title = "Peikes — Assistente Acessível"
    page.bgcolor = "#000000"
    page.padding = 20
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.SPACE_BETWEEN

    status_texto = ft.Text(
        value="Toque no botão e fale com o Peikes",
        size=24,
        weight=ft.FontWeight.BOLD,
        color="#FFFFFF",
        text_align=ft.TextAlign.CENTER,
    )

    resposta_texto = ft.Text(
        value="Pronto para comandos locais, leitura OCR offline ou consultas.",
        size=18,
        color="#E0E0E0",
        text_align=ft.TextAlign.CENTER,
    )

    def atualizar_ui(status: str, resposta: str | None = None) -> None:
        status_texto.value = status
        if resposta is not None:
            resposta_texto.value = resposta
        page.update()

    def responder_e_falar(mensagem: str, status_final: str = "Toque no botão e fale com o Peikes") -> None:
        atualizar_ui(status_final, mensagem)
        falar_texto(mensagem)

    def _ler_arquivo_worker(caminho: str) -> None:
        with fluxo_lock:
            atualizar_ui("Lendo documento...", "Extraindo texto localmente...")
            texto_extraido = ler_documento_offline(caminho)
            trecho = texto_extraido[:1200]
            responder_e_falar(trecho, "Leitura concluída")

    def ao_selecionar_arquivo(e: ft.FilePickerResultEvent) -> None:
        if not e.files or not e.files[0].path:
            threading.Thread(
                target=lambda: responder_e_falar("Nenhum arquivo selecionado.", "Leitura cancelada"),
                daemon=True,
            ).start()
            return

        caminho = e.files[0].path
        threading.Thread(target=_ler_arquivo_worker, args=(caminho,), daemon=True).start()

    file_picker = ft.FilePicker(on_result=ao_selecionar_arquivo)
    page.overlay.append(file_picker)

    def _fluxo_rota_worker() -> None:
        with fluxo_lock:
            atualizar_ui("Para onde você quer ir?", "Aguardando destino por voz...")
            falar_texto("Para onde você deseja ir?")

            destino = ouvir_microfone()
            if not destino:
                responder_e_falar("Não consegui entender o destino.", "Destino não compreendido")
                return

            atualizar_ui("Buscando rota...", f"Destino: {destino}")
            falar_texto(f"Buscando rota para {destino}")

            resultado_rota = buscar_rota_gratuita(ORIGEM_PADRAO, destino)
            responder_e_falar(resultado_rota, "Rota calculada")

    def _fluxo_ocr_worker() -> None:
        with fluxo_lock:
            atualizar_ui("Modo Leitura / OCR ativo", "Selecione um PDF, TXT ou imagem.")
            falar_texto("Modo de leitura de documentos ativado. Selecione o arquivo.")
        file_picker.pick_files(
            allow_multiple=False,
            allowed_extensions=["pdf", "txt", "png", "jpg", "jpeg", "bmp", "webp"],
        )

    def _fluxo_voz_worker() -> None:
        with fluxo_lock:
            atualizar_ui("Ouvindo...", "Comando ativado. Pode falar.")
            falar_texto("Estou ouvindo. Pode falar.")

            comando = ouvir_microfone()
            if not comando:
                responder_e_falar("Não entendi o que você disse. Tente novamente.", "Tente novamente")
                return

            comando_lower = comando.lower()

            if "rota" in comando_lower or "caminho" in comando_lower or "trajeto" in comando_lower:
                atualizar_ui("Para onde você quer ir?", f"Comando: {comando}")
                falar_texto("Qual é o endereço de destino?")

                destino = ouvir_microfone()
                if not destino:
                    responder_e_falar("Destino não compreendido.", "Rota cancelada")
                    return

                atualizar_ui("Buscando rota...", f"Destino: {destino}")
                resultado_rota = buscar_rota_gratuita(ORIGEM_PADRAO, destino)
                responder_e_falar(resultado_rota, "Rota calculada")
                return

            if "ler documento" in comando_lower or "pdf" in comando_lower or "ocr" in comando_lower:
                atualizar_ui("Modo Leitura / OCR ativo", "Abrindo seletor de arquivo...")
                falar_texto("Abrindo seletor de documento.")
                file_picker.pick_files(
                    allow_multiple=False,
                    allowed_extensions=["pdf", "txt", "png", "jpg", "jpeg", "bmp", "webp"],
                )
                return

            atualizar_ui("Consultando...", f"Você disse: {comando}")
            resposta_ia = consultar_gemini(comando)
            responder_e_falar(resposta_ia, "Resposta concluída")

    def acionar_voz(_: ft.ControlEvent) -> None:
        threading.Thread(target=_fluxo_voz_worker, daemon=True).start()

    def acionar_ocr(_: ft.ControlEvent) -> None:
        threading.Thread(target=_fluxo_ocr_worker, daemon=True).start()

    def acionar_rota(_: ft.ControlEvent) -> None:
        threading.Thread(target=_fluxo_rota_worker, daemon=True).start()

    botao_voz = ft.ElevatedButton(
        content=ft.Column(
            controls=[
                ft.Icon(ft.Icons.MIC, size=72, color="#000000"),
                ft.Text(
                    "FALAR COM PEIKES",
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color="#000000",
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        style=ft.ButtonStyle(
            bgcolor="#FFD600",
            shape=ft.RoundedRectangleBorder(radius=20),
        ),
        expand=True,
        width=float("inf"),
        on_click=acionar_voz,
    )

    botoes_inferiores = ft.Row(
        controls=[
            ft.ElevatedButton(
                "LER PDF / OCR",
                icon=ft.Icons.DOCUMENT_SCANNER,
                style=ft.ButtonStyle(
                    bgcolor="#1E1E1E",
                    color="#FFD600",
                    shape=ft.RoundedRectangleBorder(radius=15),
                ),
                height=86,
                expand=True,
                on_click=acionar_ocr,
            ),
            ft.ElevatedButton(
                "TRAJETO",
                icon=ft.Icons.DIRECTIONS_WALK,
                style=ft.ButtonStyle(
                    bgcolor="#1E1E1E",
                    color="#FFD600",
                    shape=ft.RoundedRectangleBorder(radius=15),
                ),
                height=86,
                expand=True,
                on_click=acionar_rota,
            ),
        ],
        spacing=15,
    )

    page.add(
        ft.Container(
            content=ft.Column(
                controls=[status_texto, resposta_texto],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
            alignment=ft.alignment.center,
            padding=12,
        ),
        botao_voz,
        botoes_inferiores,
    )


if __name__ == "__main__":
    ft.app(target=main)