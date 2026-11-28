# Workoutly · Trabalho Final de Desenvolvimento Mobile

O Workoutly permite que o professor publique fichas para alunos vinculados e acompanhe os treinos realizados. A aba **Modelos** guarda fichas reutilizáveis no SQLite do aparelho, separadas por conta.

## Executar no Windows com Android

Use o Visual Studio com o workload **Desenvolvimento de interface do usuário de aplicativos multiplataforma .NET**, SDK .NET 10.0.401 ou patch compatível, Android SDK 36, JDK 21, Python 3 e Docker Desktop iniciado.

1. Abra o PowerShell na pasta que contém `Workoutly.slnx` e execute os comandos abaixo. O primeiro comando gera as credenciais locais e só é necessário na primeira execução. Se o Python estiver disponível como `python`, use esse comando no lugar de `py`.

   ```powershell
   py -3 scripts/dev.py init
   docker compose up -d --wait
   py -3 scripts/dev.py migrate
   py -3 scripts/dev.py run
   ```

2. Deixe o terminal da API aberto. Acesse [a verificação de prontidão](http://localhost:5186/health/ready) no computador e confira que o campo `status` está como `ready` e `schemaVersion` vale `11`.
3. Abra `Workoutly.slnx` no Visual Studio, selecione **Workoutly.Mobile** como projeto de inicialização e escolha um **emulador Android**. Execute o app e cadastre uma conta de aluno ou professor.

O emulador Android acessa a API em `http://10.0.2.2:5186/`. Para usar um aparelho físico, configure uma instância de demonstração acessível por HTTPS e informe a URL em `src/Workoutly.Mobile/Services/ApiSettings.cs` antes de compilar.

Para encerrar a API, pressione Ctrl+C. Para parar o MySQL e preservar os dados, rode `docker compose stop`. Nas próximas execuções, reutilize o `.env` que o primeiro comando criou.

## Demonstrar o trabalho

1. Entre na aba **Modelos**, crie um modelo, adicione um exercício, marque o favorito e salve.
2. Feche e abra o app. Pesquise pelo nome, edite o modelo e salve. Abra o modelo novamente, cancele a exclusão e depois confirme para removê-lo.
3. Para demonstrar o fluxo compartilhado, vincule uma conta de aluno com o código gerado em **Meus alunos** na conta do professor. Crie uma ficha para esse aluno, escolha **Usar modelo nesta ficha** se tiver um modelo salvo e toque em **Salvar ficha**.
4. Na conta de aluno, abra **Minhas fichas**, inicie o treino, marque uma série como feita e conclua. Abra o histórico. Na conta do professor, consulte o histórico do aluno vinculado.

## Estrutura

- `src/Workoutly.Mobile` contém as telas MAUI em XAML, os ViewModels e os modelos. `Data/TemplateDao.cs` grava os modelos e seus exercícios no SQLite.
- `src/Workoutly.Api` autentica as contas e gerencia vínculos, fichas publicadas, treinos e histórico. O banco da API é o MySQL e as migrações estão em `Data/Migrations` desse projeto.
- Os avisos de atribuição acompanham o app em [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md), com as licenças em `docs/licenses`.

## Simulador iOS no Mac

Use .NET MAUI e Xcode compatíveis. Para iniciar a API no Mac, use Docker Compose com `python3` no lugar de `py -3` ou execute `./Executar-local.command` se o MySQL nativo estiver instalado. Escolha o simulador iOS na IDE.
