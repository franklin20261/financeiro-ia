# FINANCEIRO IA — primeira versão de teste

Aplicativo Android inicial para registrar entradas e despesas, calcular o saldo e consultar os últimos lançamentos. Os dados ficam em SQLite no próprio aparelho e funcionam offline.

## Gerar APK pela nuvem (recomendado para Windows com pouca RAM)

1. Crie uma conta gratuita no GitHub, se ainda não tiver.
2. Crie um repositório chamado `financeiro-ia`.
3. Envie todos os arquivos desta pasta para o repositório (incluindo `.github/workflows/build-apk.yml`).
4. Abra a aba **Actions** do repositório.
5. Se aparecer, habilite GitHub Actions.
6. Abra **Build Android APK** e clique em **Run workflow**.
7. Aguarde o processo terminar. Em **Artifacts**, baixe `financeiro-ia-apk`.
8. Extraia o ZIP e instale o APK no Android. Talvez seja necessário permitir instalação de fontes desconhecidas.

## Observações
- Esta é uma versão inicial funcional, ainda sem login, sincronização em nuvem, backup ou proteção por senha.
- Não use dados financeiros reais importantes até testar e validar backups.
- Antes de comercializar, será necessário implementar política de privacidade, termos de uso, segurança, backup e testes em diferentes aparelhos.
- O arquivo APK será produzido pelo GitHub Actions; ele não é incluído neste pacote inicial.
