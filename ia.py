# se elimina la opcion de modificacion si falla revisa el prompt de manera manual la idea central es que uses esto como un ejemplo
import requests
import json

def solicitar_configuracion():
    print("\n=== confg init ===\n")
    
    url = input("URL del endpoint GraphQL: ").strip()
    if not url:
        raise ValueError("La URL es obligatoria.")
    
    cookie = input("Cookie de autenticación (completa): ").strip()
    if not cookie:
        raise ValueError("La Cookie es obligatoria.")
    
    host = input("Host (ej: api.ejemplo.com) [dejar vacío para auto-detectar]: ").strip()
    if not host:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        host = parsed.netloc or parsed.hostname or ""
    
    referer = input("Referer [dejar vacío para usar la URL]: ").strip()
    if not referer:
        referer = url  # Usa la URL misma como Referer 
    
    try:
        id_session = int(input("idSession (número entero): ").strip())
    except ValueError:
        raise ValueError("idSession debe ser un número entero.")
    
    try:
        id_adi = int(input("idAdi (número entero): ").strip())
    except ValueError:
        raise ValueError("idAdi debe ser un número entero.")
    
    securityword = input("securityword [Enter para 'test']: ").strip()
    if not securityword:
        securityword = "test"
    
    origin = input("Origin [Enter para la URL base]: ").strip()
    if not origin:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}" if parsed.netloc else ""
    
    timezone = input("TimeZone [Enter para 'Etc/GMT+6']: ").strip()
    if not timezone:
        timezone = "Etc/GMT+6"
    
    return {
        "url": url,
        "headers": {
            "Host": host,
            "Accept": "*/*",
            "Accept-Language": "es-ES,es;q=0.8,en-US;q=0.5,en;q=0.3",
            "Accept-Encoding": "gzip, deflate, br",
            "Referer": referer,
            "content-type": "application/json",
            "securityword": securityword,
            "Origin": origin,
            "Connection": "keep-alive",
            "Cookie": cookie,
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-site",
            "Priority": "u=0"
        },
        "variables": {
            "idSession": id_session,
            "idAdi": id_adi,
            "timeZone": timezone
        }
    }

def send_message(message, config):
    payload = {
        "operationName": "messageOpenAI",
        "variables": {
            **config["variables"],
            "message": message,
            "fromCustomUrl": False
        },
        "query": """
            mutation messageOpenAI($idSession: Int!, $idAdi: Int!, $message: String!, $fromCustomUrl: Boolean, $timeZone: String!) {
                messageOpenAI(
                    idSession: $idSession
                    idAdi: $idAdi
                    message: $message
                    fromCustomUrl: $fromCustomUrl
                    timeZone: $timeZone
                ) {
                    statusCode
                    idSession
                    message
                    idAdi
                    sentimentAnalysis
                    prompt
                }
            }
        """
    }
    
    try:
        response = requests.post(
            config["url"],
            json=payload,
            headers=config["headers"],
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        return {"error": "Tiempo de espera agotado."}
    except requests.exceptions.ConnectionError:
        return {"error": "Error de conexión. Verifica la URL."}
    except requests.exceptions.HTTPError as e:
        return {"error": f"HTTP error {e.response.status_code}"}
    except Exception as e:
        return {"error": f"Error inesperado: {str(e)}"}

def mostrar_respuesta(respuesta):
    if "error" in respuesta:
        print(f"\n Error: {respuesta['error']}")
        return
    
    data = respuesta.get("data", {})
    message_openai = data.get("messageOpenAI", {})
    
    if message_openai.get("statusCode") != 200:
        print(f"\n  Código de estado anormal: {message_openai.get('statusCode')}")
    
    print("\n Respuesta de ia:")
    print(f"   {message_openai.get('message', 'Sin mensaje')}")
#ver prompt
    prompt_text = message_openai.get("prompt")
    if prompt_text:
        print("\n Prompt interno (recibido del servidor):")
        # Mostrar primeras 200 caracteres o todo si es corto
        if len(prompt_text) > 300:
            print(f"   {prompt_text[:300]}... (truncado)")
        else:
            print(f"   {prompt_text}")
    else:
        print("\n  No se encontró el campo 'prompt' en la respuesta.")
    
    # Mostrar info adicional
    sentiment = message_openai.get("sentimentAnalysis")
    if sentiment:
        sentimiento = {"1": "Negativo", "2": "Neutro", "3": "Positivo"}.get(sentiment, sentiment)
        print(f"\n Análisis de sentimiento: {sentimiento}")
    
    # Si hay errores en la respuesta se muestran
    if "errors" in respuesta:
        print("\n Errores GraphQL:")
        for err in respuesta["errors"]:
            print(f"   {err.get('message', 'Error desconocido')}")

def main():
    print("Bienvenido al cliente interactivo de IA")
    print("Configuraremos la conexión una sola vez.\n")
    
    try:
        config = solicitar_configuracion()
    except ValueError as e:
        print(f"Error en la configuración: {e}")
        return
    except KeyboardInterrupt:
        print("\nConfiguración cancelada.")
        return
    
    print("\n Configuración guardada. ¡Puedes empezar a conversar!")
    print("Comandos especiales: 'salir', 'exit' o 'quit' para terminar. Ctrl+C también funciona.\n")
    
    try:
        while True:
            user_input = input("Tú: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("salir", "exit", "quit"):
                print("bye")
                break
            
            print("Enviando mensaje...")
            response = send_message(user_input, config)
            mostrar_respuesta(response)
    except KeyboardInterrupt:
        print("\n\nPrograma terminado por el usuario.")

if __name__ == "__main__":
    main()
