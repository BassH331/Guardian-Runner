# Guardian Runner — Narrative & Technical Architecture Bible (`The Root Below`)

> **Canonical Lore Source:** [storyline/STORY_BIBLE.md](storyline/STORY_BIBLE.md) (**The Root Below**).  
> **Central Theme:** The difference between having power and being controlled by it.  
> **One-Sentence Premise:** Dain enters Elderwood Forest to find his missing adoptive father, only to discover that his bloodline holds the key to an ancient prison beneath the Great Tree — and that Andras wants him to set it free.

---

## 1. Cast & Narrative Voices

| Role | Name | Narrative Function |
| :--- | :--- | :--- |
| **Protagonist** | **Dain** | Raised by a loving adoptive father who taught him practical survival skills and how to wield an ordinary scythe while hiding his custodian ancestry. Enters Elderwood to find his missing father. |
| **Missing Father** | **The Adoptive Father** | Knew Dain's biological parents and the binding beneath Elderwood. Kept the truth hidden so Dain could live a normal life; his disappearance draws Dain into the forest. |
| **Antagonist** | **Andras** | Patient, calm, persuasive ancient entity imprisoned beneath the Great Tree. Offers power, answers, and aid through the Ancient Book to coax Dain into willingly breaking the final binding. |
| **Counter-Voice** | **The Ancient Book** | Older than Andras's current influence. Reacts to Dain's bloodline and preserves historical truths about the ancient civilisation, custodians, guardians, and relics that contradict Andras's framing. |
| **Forest Defenders** | **The Ancient Guardians** | Protectors bound to keep Andras sealed. They sense Dain's bloodline mark and attack because they cannot tell whether he came to restore the prison or break it. |

---

## 2. Level 1 Progression Across Elderwood (`0px` → `36,000px`)

Level 1 (`game_data/level_1.json`) maps the opening descent into Elderwood across 4 distinct biome zones leading toward the roots of the Great Tree:

| Zone | Range | Setting & Atmosphere | Key Encounters & Boss | Relic Awarded |
| :--- | :--- | :--- | :--- | :--- |
| **Zone 1** | `0 – 9,000 px` | **Elderwood Outskirts** — Bleeding black sap, fleeing animals, abandoned timber cabins, corrupted woodland beasts. | **Ancient Book** (`1,013 px`, Entity `10`) · **Sap-Drowned Vessel** (`BloodZombie`, `4,500 px`) | **`the_sight`** (*The Sight* — unlocks `[V]` Demon Time / second sight) |
| **Zone 2** | `9,000 – 18,000 px` | **Outer Binding & Guardian Trail** — Overgrown stone ruins, ancient wards, Guardians mistaking Dain for an intruder. | **Thornbound Watcher** (`10,500 px`, Entity `13`) · **Stone-Root Guardian** (`Gatekeeper`, `13,500 px`) | **`the_grasp`** (*The Grasp* — destructive combat force) |
| **Zone 3** | `18,000 – 27,000 px` | **The Buried Settlement** — Ruined halls of the ancient civilisation that once accepted Andras's gifts and later imprisoned him. | **Buried Archivist** (`16,800 px`, Entity `21`) · **Grove Echo** (`21,400 px`, Entity `22`) · **Ember Custodian** (`FireWizard`, `25,500 px`) | **`the_veil`** (*The Veil*) & **`the_heart`** (*The Heart*) |
| **Zone 4** | `27,000 – 36,000 px` | **Beneath the Great Tree** — Subterranean obsidian threshold where the binding strains and the bloodline truth converges. | **Fallen Custodian Shade** (`30,850 px`, Entity `28`) · **The Hollowed Warden** (`DarkRonin`, `34,500 px`) | **`the_crown`** (*The Crown* — final chamber access) |

---

## 3. The Five Relics (`game_data/storyline_config.json`)

Every relic was part of the original binding. Each grants tangible aid while pulling Dain closer to Andras (`+8` to `+15` corruption deltas balanced alongside narrative choices):

1. **`the_sight` (*The Sight*)** — Reveals hidden paths, fractures in time, and echoes (`[V]` Demon Time). *Temptation: Knowledge without restraint.*
2. **`the_grasp` (*The Grasp*)** — Amplifies melee impact and breaking power. *Temptation: Power over others.*
3. **`the_veil` (*The Veil*)** — Sharpens evasion and shadow slip across hostile terrain. *Temptation: Escaping consequences.*
4. **`the_heart` (*The Heart*)** — Sustains vitality and endurance under corruption. *Temptation: Refusing vulnerability.*
5. **`the_crown` (*The Crown*)** — Unlocks the final threshold beneath the Great Tree. *Temptation: Dominion and ownership.*

---

## 4. Corruption Stages & Endings

Corruption tracks Andras's growing influence over Dain without automatically removing player agency:

| Range | Stage | Mechanical & Narrative Impact |
| :--- | :--- | :--- |
| `0 – 20` | **Unmarked** | Minimal influence; Andras speaks with patient courtesy and curated half-truths. |
| `21 – 40` | **Touched** | Relic resonance awakens; ancient inscriptions and guardians react to the mark. |
| `41 – 60` | **Influenced** | Mid-journey threshold; Andras presses harder on survival and protecting Dain's father. |
| `61 – 80` | **Consumed** | Heavy visual vignette; guardians become uncompromisingly hostile. |
| `81 – 100` | **Bound** | Maximum resonance with the prison beneath the Great Tree; resisting Andras demands resolve. |

### The Three Endings (`EndingManager` / `EndingState`)
1. **`light` — Unbound:** Dain rejects Andras, restores the original binding using the knowledge recovered from the Ancient Book, and survives as Elderwood begins to heal.
2. **`ambiguous` — The Last Warden:** The fractured prison cannot hold on its own; Dain becomes the living replacement anchor beneath the Great Tree, sacrificing his freedom to keep Andras trapped.
3. **`dark` — The Vessel:** Dain accepts Andras's final offer and willingly breaks the binding. After a brief trembling struggle, Andras takes control and escapes into the world.

**Player agency rule:** Once the five relics have been revealed, the Ancient Book presents the final decision. Dain can restore the original binding, become the Last Warden, or release Andras. Corruption changes the pressure, dialogue and presentation around that decision; it does not select the ending.

---

## 5. Audio, HUD & Runtime Hooks

- **Main Title & Prologue:** `MainMenuState` displays `THE ROOT BELOW`; `StoryState` introduces Dain's adoptive father vanishing as black sap bleeds across Elderwood's edge.
- **Top-Right Relic Strip (`HUDOverlay`):** Displays Ruby Elixir (`health_relic_charges`) plus the 5 canonical relics: `the_sight`, `the_grasp`, `the_veil`, `the_heart`, `the_crown`.
- **Dual Narrative Whisperers (`WhispererSystem`):** Pit `Speaker.ANDRAS` (persuasive crimson text) against `Speaker.ANCIENT_BOOK` (custodian parchment/silver record).
- **Audio Lock Integrity:** Sound asset paths and hashes remain verified via `game_data/master_audio_config.json` + `.lock`.
