# THE MAZZE 1 — Python Edition

Primeira versão jogável do universo The Mazze, desenvolvida em Python com Pygame.

## Executar

```bash
python -m pip install -r requirements.txt
python src/main.py
```

## Interface

O indicador de luz fica ancorado à margem inferior esquerda e acompanha o tamanho da janela.

O Artefato-Mãe só é colocado em áreas abertas com espaço livre 3x3; se não existir uma área válida, a relocação falha em vez de o colocar num corredor.

As regiões narrativas continuam sem coordenadas ou posicionamento no mapa. Serão definidas quando a história e a geografia forem especificadas.

## Controlos atuais

- `A`: esquerda
- `S`: cima
- `Z`: baixo
- `X`: direita
- `F11`: alternar ecrã inteiro
- `ESC`: sair ou regressar ao modo janela

## Recursos e sobrevivência

- A reserva de **Luz** diminui com o tempo e mais rapidamente durante o movimento; quando chega a zero, o jogador morre.
- O alcance da luz no mundo e o brilho do jogador diminuem em conjunto com a reserva apresentada no HUD.
- Quando a Luz se esgota, a cena escurece gradualmente; o jogador regressa ao último checkpoint e a imagem reaparece suavemente, recuperando os recursos guardados.
- **Energia** existe como recurso independente da Luz. A sua função de jogo ainda não foi definida e, por isso, não tem consumo associado nesta versão.
- O checkpoint inicial é criado no início da sessão. A colocação de checkpoints no mundo e a gravação persistente ainda não estão implementadas.

## Estrutura

- `src/entities/`: jogador, luz e Artefato-Mãe.
- `src/maze/`: geração, geometria, pathfinding e mutações.
- `src/lighting/`: renderização da iluminação.
- `src/config/`: parâmetros do jogo.
- `src/ui.py`: HUD.
- `docs/`: registos de narrativa e plano técnico.

## Estado de desenvolvimento

A base atual está em estabilização. As zonas especiais já têm suporte estrutural para propriedades próprias, mas a geografia e os limites narrativos ainda serão definidos antes de serem colocados no mapa. A mutação atual abre ligações que formam ciclos; não fecha corredores.

## Regiões do mundo (infraestrutura)

O projeto já suporta regiões com regras independentes, sem definir ainda a geografia das zonas narrativas. Cada região pode controlar mutações, luz ilimitada e energia ilimitada. O registo rejeita células fora do mapa e sobreposições acidentais. Consulte `docs/TECHNICAL_ROADMAP.md` para a API e exemplos.

### Sistemas preparados

A versão inclui inventário, seleção de interações e gestão de checkpoints em memória. Ainda não existem objetos interativos ou pontos de salvamento colocados no mapa; estas APIs são a infraestrutura para as próximas mecânicas. As regiões continuam sem coordenadas narrativas.

## Objetos narrativos — preparação de recolha

- A entidade `LightBox` implementa a recolha única da **Caixa da Luz** para o inventário.
- O **Artefacto-Mãe** já é um alvo de interação (`E`). Sem a Caixa da Luz, a interação informa que o recipiente é necessário; com a caixa, o artefacto pode ser guardado no inventário e deixa de aparecer no labirinto/relocar-se.
- A Caixa da Luz surge numa área aberta 3x3 escolhida aleatoriamente em cada sessão, fora do ponto inicial e da posição inicial do Artefacto-Mãe. Esta é uma colocação provisória de teste; será substituída pela localização narrativa quando a Zona da Luz for definida.
- O sistema de deposição do Artefacto-Mãe desbloqueia logicamente a saída. A posição do Centro e da porta continua por configurar para não inventar a geografia narrativa.


### Alpha 10 — missão, Centro em espiral e porta final

- Morrer faz perder a Caixa da Luz e o Artefacto-Mãe; ambos regressam ao mundo.
- O Centro é uma estrutura de corredores em espiral, protegida contra mutações.
- O altar fica no fim da espiral; a porta fica a meio da parede direita.
- Depositar o Artefacto-Mãe restaura a Luz, interrompe as mutações e desbloqueia a porta.
- Entrar na porta termina The Mazze 1.
