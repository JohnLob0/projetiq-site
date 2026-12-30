no: prazo
titulo: Estimativa de desenvolvimento de software: por que sempre estoura e como corrigir
seo: Estimativa de desenvolvimento de software que não estoura
desc: Projeto de software atrasa porque a estimativa ignora espera, dúvida e retrabalho. Veja como estimar em faixa, com um exemplo de conta e modelo pronto.
busca: estimativa desenvolvimento de software
curta: Estime em faixa, e não em número único. Para cada parte, anote o melhor caso, o mais provável e o pior, quebre o que passar de dois dias e some à parte o tempo de espera, revisão e correção. Depois compare com o que aconteceu: o seu histórico corrige a próxima estimativa melhor do que qualquer técnica.
dor: Eu já sabia que não ia dar quando falei a data. Falei assim mesmo, e passei o projeto inteiro esperando alguém perceber.

“Quanto tempo leva?” parece uma pergunta sobre código. Na maior parte das vezes é uma pergunta sobre coragem. Quem responde sente o silêncio do outro lado da mesa e corta uns dias para a resposta ficar aceitável.

Por isso trocar de técnica, sozinho, muda pouco. A estimativa melhora quando a empresa para de punir quem diz um número honesto.

## Por que a estimativa estoura

Daniel Kahneman e Amos Tversky deram nome a isso nos anos 1970: falácia do planejamento. A gente imagina o caminho em que tudo corre bem e esquece como foram os projetos parecidos.

Em software, o que fica de fora da conta costuma ser o que acontece entre uma tarefa e outra:

- a resposta do cliente que demora quatro dias;
- a revisão parada porque o líder técnico está em reunião;
- o ambiente que não sobe na máquina nova;
- a regra de negócio que ninguém perguntou, porque parecia óbvia.

O código pode até ter levado as oito horas previstas. A entrega levou duas semanas.

## Como estimar em faixa

Peça três números para quem vai fazer: o melhor caso, o mais provável e o pior. Uma conta antiga e bem conhecida, a PERT, junta os três dando mais peso ao provável:

**(melhor + 4 × provável + pior) ÷ 6**

Suponha uma tela de cadastro com integração. Melhor caso, 3 dias. Mais provável, 5. Pior, 13. A conta dá (3 + 20 + 13) ÷ 6, ou seja, 6 dias. Se alguém tivesse respondido só o provável, você já começaria um dia atrasado.

O mais útil nem é a média. É a distância entre 3 e 13. Uma faixa larga avisa que falta informação, e a próxima tarefa deveria ser descobrir o que falta, antes de prometer data.

### Quebre o que passar de dois dias

Tarefa grande esconde dúvida. “Fazer o módulo de pagamento” vira uma aposta; “gerar o boleto” e “tratar boleto vencido” já dá para discutir.

### Some a espera em separado

Olhe os seus últimos três projetos e veja quanto tempo ficou entre “pronto para revisar” e “no ar”. Esse número é seu e vale mais do que qualquer margem de segurança tirada do ar.

:::modelo Estimativa para mandar ao cliente
Entrega: [nome]
Faixa: entre [data] e [data]
O que pode levar para a data mais distante: [dúvida ou dependência]
O que precisamos de vocês, e até quando: [lista]
Próxima atualização desta data: [dia], quando [dúvida] estiver respondida
:::

## Como dizer a faixa sem assustar o cliente

Cliente aguenta faixa. O que ele não aguenta é surpresa. Diga a data mais provável, conte o que pode empurrá-la e marque o dia em que você volta com um número mais firme. Isso muda o assunto da próxima conversa: em vez de “atrasou?”, a pergunta vira “aquela dúvida já foi resolvida?”.

Se o atraso já aconteceu, comece por este roteiro para [projeto atrasado com o cliente esperando](acervo:projeto-atrasado-cliente-esperando).

## Feche o ciclo

Guarde duas colunas: quanto foi estimado e quanto levou. Dez entregas depois, aparece um padrão. Talvez a sua equipe acerte telas e erre integrações pela metade. É uma informação valiosa, e ela também mostra quanto dinheiro cada projeto deixa, como explicamos em [[margem-por-projeto-agencia|margem por projeto]].

Cuidado para que as duas colunas não virem cobrança individual. No dia em que o número servir para apontar o dedo, todo mundo volta a inflar a estimativa ou a encolher para agradar.

E, se só o fundador consegue estimar, a fila começa nele. Veja como passar isso adiante em [[gestao-de-software-house|gestão de software house]].

?? Qual a melhor técnica de estimativa de software?
A que o time usa de verdade e compara com o resultado. A faixa de três números é um bom começo porque mostra a incerteza. Pontos de história ajudam times que já trabalham em ciclos curtos e têm histórico.
?? Quanto de margem devo colocar no prazo?
Tire do seu histórico. Compare o estimado e o real das últimas entregas e use a diferença típica. Sem histórico, trabalhe com a faixa e atualize a data quando a principal dúvida for respondida.
?? Colocar mais gente recupera um projeto atrasado?
Costuma piorar no começo. Fred Brooks escreveu isso em 1975, em “O mítico homem-mês”: quem chega precisa ser ensinado por quem já está sem tempo. Reduzir a primeira entrega é, em geral, o caminho mais curto.
