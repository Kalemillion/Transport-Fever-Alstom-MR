"""Textes de sortie du mod (MR3V, MR6V et MRV réunies depuis la révision 20) : fiche (modinfo.json) et noms traduits (strings.json). Capacité du jeu : le quart de la valeur réelle, comme partout dans TF3."""
import json, os
PUB=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'publication')      # textes en ligne, retouchés par l'auteur : la source, à corriger là-bas
F={f:dict(id='kalemillion_alstom_mr',revision=1) for f in ('mr','mrv')}      # deux familles de voitures, un seul mod ; révision publiée le 29/12/2026 (21 en interne) : l'augmenter à la prochaine mise à jour
# Descriptions de la boutique du jeu. Le français des trois rames est de l'utilisateur, mot pour mot, accent de « coût » mis à part (29/12/2026) ; les autres langues le traduisent. Sa règle : ni statistiques, ni chiffres, ni données.
DESC=dict(
 mr6v=dict(
  en='In Paris, transport has always headed for the centre. This driverless train was designed to avoid it, carrying its passengers from suburb to suburb around the capital.',
  fr='À Paris, les transports ont toujours visé le centre. Cette rame sans conducteur a été conçue pour l’éviter, et emmener ses voyageurs de banlieue en banlieue, autour de la capitale.',
  de='In Paris strebte der Nahverkehr schon immer ins Zentrum. Dieser fahrerlose Zug wurde entwickelt, um es zu meiden und seine Fahrgäste rund um die Hauptstadt von Vorort zu Vorort zu bringen.',
  es='En París, el transporte siempre ha buscado el centro. Este tren sin conductor se diseñó para evitarlo y llevar a sus viajeros de suburbio en suburbio, alrededor de la capital.',
  it='A Parigi i trasporti hanno sempre puntato al centro. Questo treno senza conducente è stato progettato per evitarlo e portare i passeggeri di periferia in periferia, intorno alla capitale.',
  nl='In Parijs was het openbaar vervoer altijd op het centrum gericht. Deze trein zonder bestuurder is ontworpen om het te mijden en zijn reizigers van voorstad naar voorstad te brengen, rond de hoofdstad.',
  pl='W Paryżu transport zawsze zmierzał do centrum. Ten pociąg bez maszynisty zaprojektowano tak, by je omijał i woził pasażerów z przedmieścia na przedmieście, wokół stolicy.',
  pt_BR='Em Paris, o transporte sempre seguiu para o centro. Este trem sem condutor foi projetado para evitá-lo e levar os passageiros de subúrbio em subúrbio, ao redor da capital.',
  ru='В Париже транспорт всегда стремился к центру. Этот поезд без машиниста создан, чтобы его избегать и возить пассажиров из пригорода в пригород, вокруг столицы.',
  ja='パリの交通は、いつも中心部を目指してきました。この無人運転列車は中心部を避け、首都の周りを郊外から郊外へと乗客を運ぶために設計されました。',
  ko='파리의 교통은 언제나 도심을 향해 왔습니다. 이 무인 열차는 도심을 피해 수도 둘레를 돌며 승객을 교외에서 교외로 실어 나르도록 설계되었습니다.',
  zh_CN='巴黎的交通历来通向市中心。这款无人驾驶列车却是为避开市中心而设计的：它环绕首都，载着乘客从一个郊区前往另一个郊区。',
  zh_TW='巴黎的交通歷來通向市中心。這款無人駕駛列車卻是為避開市中心而設計的：它環繞首都，載著乘客從一個郊區前往另一個郊區。'),
 mr3v=dict(
  en='This metro has the face, the cars and the manners of the MR6V. Its shorter length takes the driverless metro to places where ridership does not call for long trains, and at a lower cost.',
  fr='Du MR6V, ce métro en a le visage, les voitures et les manières. Sa plus courte taille emmène le métro automatique là où la fréquentation n’impose pas de gabarits longs, et ce à moindre coût.',
  de='Diese Metro hat das Gesicht, die Wagen und die Manieren des MR6V. Dank ihrer kürzeren Länge kommt die fahrerlose Metro auch dorthin, wo das Fahrgastaufkommen keine langen Züge verlangt, und das zu geringeren Kosten.',
  es='Este metro tiene la cara, los coches y los modales del MR6V. Su menor longitud lleva el metro automático allí donde la afluencia no exige trenes largos, y a un coste menor.',
  it='Questa metropolitana ha il volto, le carrozze e le maniere dell’MR6V. La sua lunghezza ridotta porta la metropolitana automatica dove l’affluenza non richiede treni lunghi, e a un costo inferiore.',
  nl='Deze metro heeft het gezicht, de rijtuigen en de manieren van de MR6V. Dankzij zijn kortere lengte komt de automatische metro ook waar de drukte geen lange treinen vereist, en dat tegen lagere kosten.',
  pl='To metro ma twarz, wagony i maniery MR6V. Dzięki mniejszej długości metro automatyczne dociera tam, gdzie liczba pasażerów nie wymaga długich składów, i to niższym kosztem.',
  pt_BR='Este metrô tem a cara, os carros e os modos do MR6V. Seu comprimento menor leva o metrô automático aonde a demanda não exige trens longos, e a um custo mais baixo.',
  ru='У этого поезда метро лицо, вагоны и манеры MR6V. Благодаря меньшей длине автоматическое метро приходит туда, где пассажиропоток не требует длинных составов, и обходится дешевле.',
  ja='顔つきも車両も走りぶりも、MR6Vそのまま。編成を短くしたことで、長い列車を必要とするほど利用者が多くない地域にも、より低い費用で自動運転のメトロを届けます。',
  ko='이 지하철은 MR6V의 얼굴과 차량, 몸가짐을 그대로 지녔습니다. 길이가 더 짧아, 긴 열차가 필요할 만큼 승객이 많지 않은 곳에도 더 적은 비용으로 무인 지하철을 데려갑니다.',
  zh_CN='这款地铁拥有与MR6V相同的面孔、车厢和脾气。更短的车身让无人驾驶地铁得以驶入客流无需长编组列车的地区，而且成本更低。',
  zh_TW='這款地鐵擁有與MR6V相同的面孔、車廂和脾氣。更短的車身讓無人駕駛地鐵得以駛入客流無需長編組列車的地區，而且成本更低。'),
 mrv=dict(
  en='Look for a pantograph in vain: unlike the other MR trains, this driverless metro, close in size to those of the historic Paris network, picks up its power at track level.',
  fr='Inutile de chercher un pantographe : contrairement aux autres MR, ce métro automatique au gabarit proche du réseau parisien historique prend son courant au ras de la voie.',
  de='Einen Dachstromabnehmer sucht man vergeblich: Anders als die übrigen MR bezieht diese fahrerlose Metro, deren Profil dem des historischen Pariser Netzes nahekommt, ihren Strom auf Gleishöhe.',
  es='No busques el pantógrafo: a diferencia de los demás MR, este metro automático, de gálibo cercano al de la red histórica de París, toma la corriente a ras de vía.',
  it='Inutile cercare il pantografo: a differenza degli altri MR, questa metropolitana automatica, dalla sagoma vicina a quella della rete storica parigina, prende la corrente a livello dei binari.',
  nl='Een stroomafnemer op het dak zoek je tevergeefs: anders dan de andere MR’s haalt deze automatische metro, met een profiel dat dicht bij dat van het historische Parijse net ligt, zijn stroom ter hoogte van het spoor.',
  pl='Pantografu nie ma co szukać: w odróżnieniu od innych MR to metro automatyczne, o skrajni zbliżonej do historycznej sieci paryskiej, pobiera prąd na poziomie toru.',
  pt_BR='Não adianta procurar o pantógrafo: ao contrário dos outros MR, este metrô automático, de gabarito próximo ao da rede histórica de Paris, recebe energia no nível da via.',
  ru='Пантограф искать бесполезно: в отличие от других MR, этот автоматический поезд метро, по габариту близкий к исторической парижской сети, получает ток на уровне пути.',
  ja='パンタグラフを探しても見つかりません。ほかのMRと違い、パリの歴史ある路線網に近い車体寸法を持つこの自動運転メトロは、線路の高さから電力を取ります。',
  ko='팬터그래프는 찾아봐야 소용없습니다. 다른 MR과 달리, 파리의 유서 깊은 노선망에 가까운 차체 규격을 지닌 이 무인 지하철은 선로 높이에서 전력을 얻습니다.',
  zh_CN='别找受电弓了：与其他MR不同，这款无人驾驶地铁的车体尺寸接近巴黎历史悠久的地铁网络，并在轨道高度取电。',
  zh_TW='別找集電弓了：與其他MR不同，這款無人駕駛地鐵的車體尺寸接近巴黎歷史悠久的地鐵路網，並在軌道高度取電。'),
 metropolis=dict(
  en='The people of the Paris region voted for the look of these metros. They also won the best seat in the house: with no driver’s cab, the view ahead belongs to the passengers.',
  fr='Les Franciliens ont voté pour choisir l’allure de ces métros. Ils y ont aussi gagné la meilleure place : sans cabine de conduite, la vue sur la voie appartient aux voyageurs.',
  de='Die Bewohner der Region Paris haben über das Aussehen dieser Metros abgestimmt. Den besten Platz gab es dazu: Ohne Führerstand gehört der Blick nach vorn den Fahrgästen.',
  es='Los habitantes de la región de París votaron el aspecto de estos metros. Y se llevaron el mejor sitio: sin cabina de conducción, la vista de la vía es de los viajeros.',
  it='Gli abitanti della regione di Parigi hanno votato l’aspetto di queste metropolitane. E si sono aggiudicati il posto migliore: senza cabina di guida, la vista sui binari è dei passeggeri.',
  nl='De inwoners van de regio Parijs stemden over het uiterlijk van deze metro’s. Ze kregen er de beste plek bij: zonder stuurcabine is het uitzicht op het spoor voor de reizigers.',
  pl='Mieszkańcy regionu paryskiego wybrali wygląd tych pociągów w głosowaniu. Zyskali też najlepsze miejsce: bez kabiny maszynisty widok na tory należy do pasażerów.',
  pt_BR='Os moradores da região de Paris votaram no visual destes metrôs. E ganharam o melhor lugar: sem cabine de condução, a vista dos trilhos é dos passageiros.',
  ru='Облик этих поездов метро жители Парижского региона выбрали голосованием. А заодно получили лучшие места: кабины машиниста нет, и вид на пути достаётся пассажирам.',
  ja='この車両のデザインは、パリ地域の住民の投票で選ばれました。おまけに特等席も手に入りました。運転室がないので、前方の眺めは乗客のものです。',
  ko='이 지하철의 디자인은 파리 지역 주민들의 투표로 정해졌습니다. 주민들은 가장 좋은 자리도 얻었습니다. 운전실이 없어 앞쪽 선로 풍경은 승객의 차지입니다.',
  zh_CN='这些地铁列车的外观由巴黎大区居民投票选出。他们还赢得了最佳座位：车上没有驾驶室，前方轨道的风景全归乘客。',
  zh_TW='這些地鐵列車的外觀由巴黎大區居民投票選出。他們還贏得了最佳座位：車上沒有駕駛室，前方軌道的風景全歸乘客。'))
PROPRE=dict(mr3v='MR3V',mr6v='MR6V',mrv='MRV')      # noms propres, écrits tels quels ; choisis par l'utilisateur
GROUPE='Metropolis MR'      # nom du groupe dans la boutique, choisi par l'utilisateur ; les rames gardent MR6V et MR3V
CLE=lambda n,q:f'VEHICLE_TRAIN_{n.upper()}_{q}'
VOITURE=dict(mr_extremite='mr6v',mr_remorque='mr6v',mr_motrice='mr6v',mrv_extremite='mrv',mrv_remorque='mrv')      # les voitures ne se vendent qu'en rame : elles portent le nom de la rame
def fiche(): return json.load(open(PUB+'/tf3/modinfo.json',encoding='utf8'))      # page mod.io de Transport Fever 3
def chaines(): return {l:{CLE(n,'DESCRIPTION'):DESC[n][l] for n in ('mr3v','mr6v','mrv','metropolis')} for l in DESC['mr6v']}      # les noms sont propres : écrits tels quels, jamais traduits
