// Erro esperado do domínio: o CLI o converte em {"ok":false,"error":{"code","message"}} com exit code 1.
// Códigos: ENTRADA_INVALIDA, NAO_ENCONTRADO, DUPLICADO, CONFLITO, DADOS_CORROMPIDOS, SEM_ROTA, OPERACAO_INVALIDA.
export class AppError extends Error {
  code: string;
  constructor(code: string, message?: string) {
    super(message ?? code);
    this.code = code;
  }
}
