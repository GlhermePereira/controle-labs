from rest_framework.views import exception_handler


def mensagem_padronizada(exc, context):
    resposta = exception_handler(exc, context)
    if resposta is None:
        return None

    detalhes = resposta.data
    if isinstance(detalhes, dict):
        detalhes = detalhes.copy()
    else:
        detalhes = {"mensagem": detalhes}

    if resposta.status_code == 401:
        erro = "É necessário realizar a autenticação."
    elif resposta.status_code == 403:
        erro = "Você não possui permissão para executar esta operação."
    elif resposta.status_code == 404:
        erro = "O recurso solicitado não foi encontrado."
    elif resposta.status_code == 405:
        erro = "Este método HTTP não é permitido para a operação solicitada."
    else:
        erro = "Não foi possível concluir a operação solicitada."

    resposta.data = {
        "erro": erro,
        "detalhes": detalhes,
    }
    return resposta
