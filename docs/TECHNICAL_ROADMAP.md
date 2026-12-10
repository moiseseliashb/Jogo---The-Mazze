# Plano técnico — The Mazze 1

1. Estabilizar geração, colisão, pathfinding e mutações.
2. Definir o mapa composto por regiões e as regras de cada zona.
3. Implementar estados do Artefato-Mãe, Caixa da Luz, inventário e interação.
4. Implementar Centro, deposição, abertura da porta e final.
5. Implementar energia, morte, pontos de salvamento e recuperação.
6. Implementar caravelhos, comportamento, drenagem e combate.
7. Completar menus, pausa, HUD, áudio e feedback visual.
8. Executar testes prolongados, otimizar e preparar a transição para Unity.

## Regras de arquitetura

- Regiões podem definir se aceitam mutações, luz ilimitada e energia ilimitada.
- A mutação atual só abre paredes que ligam corredores existentes, criando ciclos.
- Regiões registadas como permanentes não podem ser alteradas pelo sistema de mutação.
- Não desenhar zonas narrativas no mapa até o criador definir a sua geografia.
- Preservar o sistema de iluminação existente durante as melhorias visuais.

## Regiões do mundo — arquitetura preparada

O módulo `src/world/regions.py` contém `WorldRegion` e `RegionRegistry`.
O registo descreve as regras das regiões sem determinar a sua posição no mapa.

Cada região pode declarar:

- `region_type`: identidade funcional da região (por exemplo, `light`, `energy`, `permanent` ou `mutable`).
- `mutations_enabled`: se o sistema de mutação pode alterar as suas células.
- `light_unlimited`: se a luz do jogador é ilimitada dentro da região.
- `energy_unlimited`: se a energia definida pelo jogo é ilimitada dentro da região.

As células de duas regiões não podem sobrepor-se implicitamente. Uma tentativa de sobreposição gera `ValueError`, evitando regras ambíguas. A geografia continua por definir e não foi criada nenhuma zona fictícia no mapa.

A classe `Maze` disponibiliza `register_region`, `get_region_at`, `is_mutable`, `is_light_unlimited_at` e `is_energy_unlimited_at`. A revisão do mapa (`maze.revision`) aumenta apenas quando uma ou mais células realmente mudam, permitindo invalidar caches de pathfinding/distância com segurança.

Exemplo futuro, quando a localização for decidida:

```python
maze.register_region(
    "zona_da_luz",
    cells_da_zona,
    mutations_enabled=False,
    light_unlimited=True,
    region_type="light",
)
```

Este exemplo documenta a API; não é executado nem atribui localização à Zona da Luz nesta versão.


## Decisão de produção — geografia das regiões

A infraestrutura para regiões permanece disponível, mas nenhuma zona narrativa será posicionada nesta fase. A definição de coordenadas, limites e ligações entre zonas fica adiada até à etapa de integração da história.

## Artefato-Mãe — pontos de aparecimento

O artefato só pode ser colocado no centro de uma área aberta 3x3. Não existe fallback para corredores ou becos; se não houver uma área válida, a relocação não acontece.

## Infraestrutura de jogador — Alpha seguinte

- `systems/inventory.py`: inventário com capacidade, inclusão, consulta e remoção de itens.
- `systems/interactions.py`: seleção do objeto interativo mais próximo, prompt e chamada de interação.
- `world/checkpoints.py`: snapshot em memória da posição e reserva de luz no último ponto salvo.
- `Light.update(..., consumption_enabled=False)`: permite que uma região com `light_unlimited=True` suspenda o consumo da luz sem alterar o efeito visual.

A geografia das regiões continua deliberadamente vazia. `energy_unlimited` permanece como propriedade de região para o recurso de energia independente, cuja função de gameplay será definida antes de o ligar a ações do jogador.


## Alpha 5 — Recursos e sobrevivência

- Separada a reserva de Luz do recurso independente Energia.
- Implementada a morte quando a Luz chega a zero.
- Implementado o regresso automático ao último checkpoint após uma breve pausa.
- O checkpoint guarda posição, Luz e Energia; nesta fase só existe o checkpoint inicial em memória.
- A função mecânica da Energia permanece por definir; não foi inventado um uso para esse recurso.

## Alpha 8 — objetos narrativos e recolha

- Criada a entidade interativa `LightBox`, com recolha única e integração no inventário.
- O Artefacto-Mãe passou a ser alvo de interação pela tecla `E`.
- Sem a Caixa da Luz, o prompt explica o requisito; com a caixa, o artefacto é adicionado ao inventário e deixa de ser desenhado ou relocalizado.
- A Caixa da Luz não foi colocada no mapa porque a sua localização pertence à Zona da Luz, cuja geografia ainda não foi definida.
- O Centro e a deposição permanecem para a fase seguinte, quando o padrão/localização do Centro estiver definido.


## Alpha 10 — Centro e saída

- Penalização de morte: remover Caixa da Luz e Artefacto-Mãe do inventário e repor os objectos no mundo.
- Estrutura do Centro: corredor em espiral com altar terminal, sem mutações.
- Porta final: abertura no centro da parede direita; só permite entrada após a restauração.
- Restauração: Luz estabilizada e mutações desactivadas.
