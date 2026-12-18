<h1 align="center">cgPilot</h1>

<p align="center">
  <strong>Полный CG-пайплайн для ИИ-агентов. Студийная дисциплина, ревью на каждом этапе.</strong><br>
  От первого брифа до финального кадра в Blender и ArtCraft. Ведущий художник — Codex или Claude Code.
</p>

<p align="center">
  <a href="https://github.com/viamindev/cgPilot/actions/workflows/check.yml"><img src="https://github.com/viamindev/cgPilot/actions/workflows/check.yml/badge.svg" alt="Тесты"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="Лицензия MIT"></a>
  <img src="https://img.shields.io/badge/Codex-ready-111111?logo=openai&logoColor=white" alt="Codex">
  <img src="https://img.shields.io/badge/Claude_Code-ready-d97757?logo=claude&logoColor=white" alt="Claude Code">
  <img src="https://img.shields.io/badge/Blender-MCP-e87d0d?logo=blender&logoColor=white" alt="Blender MCP">
</p>

<p align="center">
  <a href="README.md">English</a> &nbsp;·&nbsp; <strong>Русский</strong>
</p>

<p align="center">
  <a href="#быстрый-старт"><strong>Быстрый старт</strong></a> &nbsp;·&nbsp;
  <a href="#пайплайн">Пайплайн</a> &nbsp;·&nbsp;
  <a href="#команда">Команда</a> &nbsp;·&nbsp;
  <a href="#сделано-в-cgpilot">Витрина</a> &nbsp;·&nbsp;
  <a href="#документация">Документация</a>
</p>

<p align="center">
  <a href="docs/images/alder-creek-breakdown.webp"><img src="docs/images/alder-creek-breakdown.webp" width="100%" alt="Мотель Alder Creek собирается, пока к нему подъезжает машина. Кадр проходит путь от сетки до шейдинга и цветокоррекции."></a><br>
  <sub><strong>Alder Creek Motel</strong> &nbsp;·&nbsp; лэйаут → модели → риг → анимация → лукдев → финиш, один шот, собранный в cgPilot</sub>
</p>

## Зачем cgPilot

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>🎬 Весь пайплайн</h3>
      Бриф, лэйаут, моделинг, лукдев, риггинг, анимация, рендер, композ, монтаж и звук. Один скилл ведёт шот целиком, а не отдельный шаг.
    </td>
    <td width="33%" valign="top">
      <h3>🔒 Ничего без проверки</h3>
      Каждый этап закрывается по заранее заданным доказательствам, слепому независимому ревью и аудиту Gatekeeper. <code>stage.py</code> не даёт перескочить вперёд, а лид никогда не принимает свою работу сам.
    </td>
    <td width="33%" valign="top">
      <h3>🦴 Анатомия без ошибок</h3>
      Отдельный ревьюер проверяет суставы, веса скиннинга, хваты и перенос веса в каждом кадре, вплоть до одной руки на руле.
    </td>
  </tr>
  <tr>
    <td valign="top">
      <h3>🔁 Исправления идут к причине</h3>
      Дефект, найденный поздно, возвращается на тот этап, где он возник. Переделывается только зависящая от него работа.
    </td>
    <td valign="top">
      <h3>🆓 Свободные инструменты</h3>
      По умолчанию Blender, EffectCraft, FilmCraft и SoundCraft. Бесплатные ассеты из вашей библиотеки, Fab, Quixel и Poly Haven, права на каждый ассет записаны.
    </td>
    <td valign="top">
      <h3>💾 Продолжает с того же места</h3>
      Состояние этапов, доказательства и ревью хранятся в папке проекта. Новая сессия продолжает ту же работу.
    </td>
  </tr>
</table>

## Пайплайн

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/pipeline-ru-dark.svg">
  <img src="docs/images/pipeline-ru-light.svg" width="100%" alt="Этапы cgPilot: бриф, лэйаут, модели, затем параллельно лукдев и риг, анимация, финиш и финальное ревью. Между этапами стоят гейты, а проваленные проверки возвращаются на этап, где причина.">
</picture>

Этап открывается только после того, как пройден гейт предыдущего. На каждом гейте:

1. **Доказательства заданы заранее.** Кадры с камеры шота, шесть ракурсов и сетка для каждой ключевой модели, beauty-кадры из финального рендера, плейбек на скорости показа. Удачные ракурсы не выбрать.
2. **Ревьюеры смотрят вслепую.** Сначала оценивают кадр, потом видят список построенного и отвечают `KEEP`, `FIX` или `NEEDS EVIDENCE`.
3. **Gatekeeper проверяет процесс.** Все файлы на месте, проверяли нужные ревьюеры, прошлые замечания перепроверены, нет работы из следующих этапов.
4. **`stage.py` закрывает этап.** Он отказывает, пока всё это не лежит на диске. После трёх неудачных кругов решение за вами.

[Как устроены этапы и гейты, с разобранным примером →](docs/stages.md) <sub>(на английском)</sub>

## Команда

Один лид собирает. Четыре специалиста только читают, проверяют работу и никогда не трогают сцену. У каждой роли своя модель и свой уровень reasoning effort: высокий там, где ошибка дорога, ниже там, где проверка идёт по чеклисту.

| Роль | Что делает | Codex | Claude Code |
| --- | --- | --- | --- |
| **Лид** | Проводит интервью, собирает сцену в Blender и ArtCraft, снимает доказательства, ведёт этапы | `$cgpilot`<br><sub>GPT-6.3 Astra · persistent</sub> | `/cgpilot`<br><sub>Opus · medium или high</sub> |
| **Ревьюер** | Оценивает композицию, модели, свет и материалы по доказательствам | `cgpilot_reviewer`<br><sub>Astra · medium</sub> | `cgpilot-reviewer`<br><sub>Opus · medium</sub> |
| **Ревьюер анатомии** | Проверяет тела и конечности: суставы, веса, контакты, перенос веса | `cgpilot_anatomy_reviewer`<br><sub>Astra · high</sub> | `cgpilot-anatomy-reviewer`<br><sub>Opus · high</sub> |
| **Gatekeeper** | Проверяет каждый гейт и выносит PASS или BLOCK | `cgpilot_gatekeeper`<br><sub>Astra · medium</sub> | `cgpilot-gatekeeper`<br><sub>Sonnet · medium</sub> |
| **Скаут** | Ищет референсы образа и движения, бесплатные ассеты и проверяет права | `cgpilot_scout`<br><sub>Astra · medium</sub> | `cgpilot-scout`<br><sub>Sonnet · medium</sub> |

Настройки лежат в профилях в [`agents/`](agents), их можно менять там. В [руководстве по моделям](skills/cgpilot/references/models.md) — команды запуска и когда поднимать effort.

## Сделано в cgPilot

<p align="center">
  <a href="docs/images/alder-creek-steering.webp"><img src="docs/images/alder-creek-steering.webp" width="55.65%" alt="Вид от водителя. Руки перехватывают руль на повороте и меняют хват, когда машина выравнивается."></a>
  <a href="docs/images/alder-creek-framing.webp"><img src="docs/images/alder-creek-framing.webp" width="42.4%" alt="Вид сбоку. Оранжевые линии показывают поле зрения камеры, стрелка — её направление."></a><br>
  <sub><strong>Анимация рук</strong> &nbsp;·&nbsp; вид от водителя и вид сбоку с кадрированием камеры</sub>
</p>

- **Анатомия** · Лимиты запястий и контакт пальцев с ободом руля проверены на протяжении всего поворота.
- **Вес и инерция** · Одна рука держит нагрузку, другая отпускает руль, проходит по дуге и снова ложится на обод.
- **Ассеты сцены** · Машины, пикап, ели, кусты, трава, придорожный реквизит и PBR-карты для асфальта, дерева и черепицы.

<p align="center">
  <a href="docs/images/alder-creek-final.webp"><img src="docs/images/alder-creek-final.webp" width="100%" alt="Чёрная Impala поворачивает к мотелю. Красный неон и тёплый свет окон отражаются на мокрой дороге."></a><br>
  <sub><strong>Финальный кадр</strong> &nbsp;·&nbsp; рендер в Blender Cycles, цветокоррекция в EffectCraft</sub>
</p>

## Быстрый старт

<details open>
<summary><strong>Claude Code</strong> · одна сессия, все роли</summary>

Работает на macOS и Linux.

```sh
git clone https://github.com/viamindev/cgPilot.git "$HOME/developer/cgPilot"
claude --plugin-dir "$HOME/developer/cgPilot"
```

Введите `/cgPilot:cgpilot` и затем свой бриф.

</details>

<details>
<summary><strong>Codex</strong> · только скилл, для планирования и критики</summary>

Вставьте в Codex при доступном [skill installer](https://learn.chatgpt.com/docs/build-skills), затем откройте новую сессию и введите `$cgpilot` с брифом.

```text
$skill-installer install https://github.com/viamindev/cgPilot/tree/main/skills/cgpilot
```

Гейтам нужны роли ревьюеров. Для продакшена используйте [полную установку](docs/install.md#full-setup-with-all-roles).

</details>

**Первый бриф**

```text
$cgpilot Чёрный седан ночью под дождём сворачивает к придорожному мотелю.
Один шот на шесть секунд, 16:9, финал — отгрейженный рендер в 4K.
```

**Приносите референсы, если они есть.** Фото, кадр из фильма или набросок задают камеру, свет и материалы гораздо точнее слов. В начале cgPilot спросит, с чего начинаем: с референсов, с текста с подбором референсов для вас или только с текста.

cgPilot задаёт вопросы, пока бриф не станет ясным, ждёт вашего одобрения и сначала ставит камеру на этапе лэйаута, до любого финального моделинга. Вы утверждаете бриф, камеру и итог. Всё между ними собирается, проверяется и исправляется этап за этапом.

Пишите на любом языке: брифы, решения и записи опыта cgPilot ведёт на английском.

Нужны Python 3.11+ и подключение [Blender MCP](docs/install.md) для 3D. [Полная установка со всеми ролями →](docs/install.md#full-setup-with-all-roles)

## Документация

Подробная документация на английском.

| | |
| --- | --- |
| [Установка](docs/install.md) | Требования, роли, полная установка для обоих клиентов, обновление |
| [Этапы и гейты](docs/stages.md) | Восемь этапов, цикл гейта, на что опирается каждый этап, разобранный пример |
| [Руководство](docs/guide.md) | Структура проекта, приватность и синхронизация журнала, ассеты, лицензии инструментов |
| [Улица в синий час](docs/street-at-dusk.md) | Сессия планирования от брифа до выбранной камеры |
| [Глоссарий](GLOSSARY.md) | Этап, гейт, ключевая модель, KEEP, FIX и остальные термины |
| [Как участвовать](CONTRIBUTING.md) | Как сообщить о проблеме, изменить скилл и прогнать проверки |

---

<p align="center">
  <strong>Свободные инструменты</strong> &nbsp; Blender · EffectCraft · FilmCraft · SoundCraft · Python · FFmpeg<br>
  <sub>cgPilot распространяется по лицензии MIT. ИИ-сервисы могут быть платными. Перед сдачей проверьте <a href="docs/guide.md#tools-and-licenses">лицензии инструментов</a> и <a href="docs/guide.md#assets">права на ассеты</a>.</sub>
</p>
