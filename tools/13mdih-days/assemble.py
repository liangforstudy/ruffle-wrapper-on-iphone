"""Write the edited AS3 sources for the Days 7-13 mod into an import folder."""
import json, os, re, shutil, sys
SRC = 'decompiled/scripts'  # JPEXS: java -jar ffdec.jar -export script decompiled v4.swf
OUT = 'imp'
FLA = '\u00a713moreDaysAG_fla\u00a7'
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT + '/' + '?13moreDaysAG_fla?', exist_ok=True)
days = json.load(open('days.json'))


def rd(p):
    return open(os.path.join(SRC, p), encoding='utf-8').read()


def wr(p, s):
    open(os.path.join(OUT, p), 'w', encoding='utf-8').write(s)


def sub(s, old, new, count=1):
    if s.count(old) < 1:
        raise SystemExit('pattern not found: ' + old[:80])
    return s.replace(old, new, count)

# ---------- GameInstance
s = rd('GameInstance.as')
s = sub(s, 'this.Levels = [Level01,Level02,Level03,Level04,Level05,Level06];',
        'this.Levels = [Level01,Level02,Level03,Level04,Level05,Level06,Level06,Level06,Level06,Level06,Level06,Level06,Level06];')
s = sub(s, 'if(g.cGame.cLevel > 6)', 'if(g.cGame.cLevel > 13)')
s = sub(s, 'g.cGame.cLevel = 6;', 'g.cGame.cLevel = 13;')
wr('GameInstance.as', s)

# ---------- aiPlayer: save progress through day 13
s = rd('aiPlayer.as')
s = sub(s, '         ++g.cGame.cLevel;\n         if(g.cGame.cLevel < 7)',
        '         ++g.cGame.cLevel;\n'
        '         Level06.FinalDay = 13;\n'
        '         if(g.cGame.cLevel == 13 && !Level06.SecretExit)\n         {\n'
        '            Level06.FinalDay = 12;\n            g.cGame.cLevel = 14;\n         }\n'
        '         Level06.SecretExit = false;\n'
        '         if(g.cGame.cLevel < 14)')
wr('aiPlayer.as', s)
s = rd('Ending.as')
s = sub(s, '      public var Level:GameLevel;\n', '      public var Level:GameLevel;\n\n      public var Secret:Boolean = false;\n')
s = sub(s, '         g.Player.levelCompleted();', '         if(this.Secret)\n         {\n            Level06.SecretExit = true;\n         }\n         g.Player.levelCompleted();')
wr('Ending.as', s)

# ---------- aiUnit: enemies keep getting a bit faster
s = rd('aiUnit.as')
s = sub(s, '            case 6:\n               this.attSpeed *= 1.25;\n         }',
        '            case 6:\n               this.attSpeed *= 1.25;\n               break;\n'
        '            default:\n               this.attSpeed *= 1.25 + (g.cGame.cLevel - 6) * 0.03 + (g.cGame.cLevel == 13 ? 0.12 : 0);\n         }')
wr('aiUnit.as', s)

# ---------- timeline classes
fla = '?13moreDaysAG_fla?/'
s = rd(fla + 'menu_282.as')
s = sub(s, 'if(g.cGame.cLevel < 7)', 'if(g.cGame.cLevel < 14)')
s = sub(s, 'g.cGame.cLevel = 6;', 'g.cGame.cLevel = Level06.FinalDay;')
wr(fla + 'menu_282.as', s)

s = rd(fla + 'mission_319.as')
extra = ''.join('            case %d:\n               this.str += " %s";\n               break;\n' % (d, r)
                for d, r in [(7, 'VII'), (8, 'VIII'), (9, 'IX'), (10, 'X'), (11, 'XI'), (12, 'XII')])
s = sub(s, '            case 6:\n               this.str += " VI";\n',
        '            case 6:\n               this.str += " VI";\n               break;\n' + extra +
        '            case 13:\n               this.str += " XIII";\n')
wr(fla + 'mission_319.as', s)

s = rd(fla + 'uiKeys_200.as')
s = sub(s, 'if(g.cGame.cLevel == 6)', 'if(g.cGame.cLevel == 6 || g.cGame.cLevel == 7 || g.cGame.cLevel == 10 || g.cGame.cLevel == 13)')
wr(fla + 'uiKeys_200.as', s)

ICON = '[0,1,2,3,4,5,6,6,4,5,6,1,5,6][g.cGame.cLevel]'
s = rd(fla + 'uiProgress_205.as')
s = sub(s, 'this.icon_mc.gotoAndStop(g.cGame.cLevel);', 'this.icon_mc.gotoAndStop(%s);' % ICON)
wr(fla + 'uiProgress_205.as', s)

s = rd(fla + 'uiQuest_208.as')
s = sub(s, 'this.icon_mc.gotoAndStop(param1);', 'this.icon_mc.gotoAndStop([0,1,2,3,4,5,6,6,4,5,6,1,5,6][param1]);')
wr(fla + 'uiQuest_208.as', s)

# ---------- Translator: quest names (English text for every language)
QUESTS = {
    7: 'A skull, a fire and a prisoner',
    8: 'Find the 5 demon skulls',
    9: 'Light the 5 eternal fires',
    10: 'Free the 6 prisoners',
    11: 'Liberate 60 lost souls',
    12: 'Gather the skulls and light the fires',
    13: 'Skulls, fires and prisoners',
}
s = rd('Translator.as')
anchor = '         Translator.sentence("quest6","de","Befreie die Gefangenen");\n'
add = ''
for d, t in QUESTS.items():
    for lang in ['en', 'fr', 'es', 'pt', 'de']:
        add += '         Translator.sentence("quest%d","%s","%s");\n' % (d, lang, t)
s = sub(s, anchor, anchor + add)
wr('Translator.as', s)

# ---------- Dialogs: Guardian lines (English bank; other languages fall back to English)
DIA = {
    '7A': ["Six days behind you. The days ahead will ask for everything you have learned.",
           "Today is short. Find a demon skull, light an eternal fire and free a prisoner.",
           "The cell key is somewhere nearby. Locked doors need their coloured key."],
    '7B': ["Not finished yet.", "One skull, one fire, one prisoner. Then come back."],
    '8A': ["The demons have hidden new skulls in these halls.",
           "Find all 5 before their owners come looking for them."],
    '8B': ["You still need to find all the demon skulls.", "Come back when you are done."],
    '9A': ["Someone has let the eternal fires go cold.",
           "Find the 5 fires and light them again. Their heat keeps the gates shut."],
    '9B': ["Some fires are still cold.", "Light all of them, then come back."],
    '10A': ["More prisoners. The lost souls never learn.",
            "Find the cell keys and set all 6 of them free."],
    '10B': ["Prisoners are still locked up.", "Come back when every cell is open."],
    '11A': ["This is their nest. They will come at you from every side.",
            "Liberate 60 lost souls, and do not stop moving."],
    '11B': ["The nest is still full.", "Liberate 60 lost souls, then come back."],
    '12A': ["Two rites tonight. Gather 4 demon skulls and light 4 eternal fires.",
            "Do both and the gate will open, and your days here will be over.",
            "Unless... some walls in this place are not what they seem."],
    '12B': ["The rites are not finished.", "Every skull and every fire. Come back when you are done."],
    '13A': ["You found the hidden way. Few ever do. This is the thirteenth day.",
            "It was never meant to be survived. Skulls, fires, prisoners, all at once.",
            "Finish it and you are truly free."],
    '13B': ["Not yet. Every skull, every fire, every prisoner.", "Come back when it is done."],
}
s = rd('Dialogs.as')
m = re.search(r'(public function initEN\(\) : \*.*?)(\n      \}\n)', s, re.S)
block = ''
for k, lines in DIA.items():
    block += '\n         _loc1_ = new Dialog("gk%s","en");\n' % k
    for ln in lines:
        block += '         _loc1_.line(1,"%s");\n' % ln.replace('"', '\\"')
    block += '         this.Bank.push(_loc1_);'
s = s[:m.end(1)] + block + s[m.end(1):]
wr('Dialogs.as', s)

# ---------- Level06: original Day 6, plus data-driven Days 7-13
PAL = {
    7:  dict(door='DoorA',  walls=['WallB1', 'WallB2', 'WallJ1'], floor='FloorA',
             units=[('aiTheMask', 100), ('aiClown', 100), ('aiJoker', 60)], weapon=5),
    8:  dict(door='DoorB',  walls=['WallD1', 'WallD2', 'WallD3'], floor='FloorB1',
             units=[('aiButcher', 100), ('aiJoker', 80), ('aiPonchoLibre', 60)], weapon=5),
    9:  dict(door='DoorC1', walls=['WallC1', 'WallC2', 'WallC3'], floor='FloorC1',
             units=[('aiJoker', 100), ('aiButcher', 80), ('aiClown', 80), ('aiTheMask', 40)], weapon=6),
    10: dict(door='DoorD1', walls=['WallA1', 'WallA2', 'WallJ1'], floor='FloorB2',
             units=[('aiPonchoLibre', 100), ('aiButcher', 100), ('aiTheMask', 60)], weapon=6),
    11: dict(door='DoorB',  walls=['WallI1', 'WallI2', 'WallJ1'], floor='FloorC1',
             units=[('aiJoker', 100), ('aiButcher', 100), ('aiPonchoLibre', 100), ('aiTheMask', 80), ('aiClown', 100)], weapon=6),
    12: dict(door='DoorC2', walls=['WallD1', 'WallB2', 'WallD3'], floor='FloorA',
             units=[('aiJoker', 100), ('aiButcher', 100), ('aiPonchoLibre', 80), ('aiTheMask', 60), ('aiClown', 80)], weapon=6),
    13: dict(door='DoorD2', walls=['WallC1', 'WallI2', 'WallJ1'], floor='FloorB2',
             units=[('aiJoker', 100), ('aiButcher', 100), ('aiPonchoLibre', 100), ('aiTheMask', 100), ('aiClown', 100)], weapon=6),
}
from gendays import DAYS
s = rd('Level06.as')
s = sub(s, '      public function Level06()\n      {\n         super();\n',
        '      public static var SecretExit:Boolean = false;\n\n      public static var FinalDay:Number = 13;\n\n'
        '      private var Day:Number;\n\n      private var KillQuest:Boolean;\n\n'
        '      public function Level06()\n      {\n         super();\n'
        '         this.Day = g.cGame.cLevel;\n         this.KillQuest = false;\n         Level06.SecretExit = false;\n'
        '         if(this.Day >= 7)\n         {\n            this.setupDay(this.Day);\n            return;\n         }\n')
s = sub(s, '      override protected function createNodes() : *\n      {\n',
        '      override protected function createNodes() : *\n      {\n'
        '         if(this.Day >= 7)\n         {\n            this.buildDay(this.Day);\n            return;\n         }\n')
fn = []
fn.append('      override public function unitKilled(param1:aiUnit) : *\n      {\n'
          '         if(!this.KillQuest)\n         {\n            return;\n         }\n'
          '         --ActionsToDo;\n         if(ActionsToDo >= 0)\n         {\n'
          '            ui.Progress.activate(ActionsToDo,ActionsTotal);\n'
          '            if(ActionsToDo == 0 && g.PortalKeeper)\n            {\n'
          '               g.PortalKeeper.destroyPortalKeeper();\n            }\n         }\n      }\n')
setup = '      private function setupDay(param1:Number) : *\n      {\n         switch(param1)\n         {\n'
for d in range(7, 14):
    p, P, D = DAYS[d], PAL[d], days[str(d)]
    fz = D['zones']
    total = p.get('kill') or (p.get('skulls', 0) + p.get('fires', 0) + p.get('prisoners', 0))
    b = '            case %d:\n' % d
    b += '               ActionsTotal = %d;\n               MapW = %d;\n               MapH = %d;\n' % (total, D['W'], D['H'])
    b += '               LookR = %r;\n' % round(D['look'], 5)
    if p.get('kill'):
        b += '               this.KillQuest = true;\n'
    for u, w in P['units']:
        b += '               UnitSelection.choice(%s,%d);\n' % (u, w)
    b += '               TexMapDoors = new TextureMap(Materials.%s);\n' % P['door']
    b += '               TexMapDoors.mat(0,2,Materials.Door01);\n'
    b += '               TexMapDoors.mat(0,3,Materials.%s);\n' % P['walls'][0]
    b += '               TexMapWalls = new TextureMap(Materials.%s);\n' % P['walls'][0]
    b += '               TexMapWalls.mat(0,2,Materials.%s);\n' % P['walls'][1]
    b += '               TexMapWalls.mat(0,3,Materials.%s);\n' % P['walls'][2]
    b += '               TexMapWalls.mat(%d,0,Materials.WallI1);\n' % fz
    b += '               TexMapWalls.mat(%d,2,Materials.WallI2);\n' % fz
    b += '               TexMapFloors = new TextureMap(Materials.%s);\n' % P['floor']
    b += '               TexMapFloors.mat(%d,1,Materials.FloorB1);\n' % fz
    b += '               TexMapFloors.mat(%d,2,Materials.FloorB2);\n' % fz
    b += '               TexMapCeils = new TextureMap(Materials.Ceil01);\n'
    b += '               WeaponMap = [%s];\n' % ','.join([str(P['weapon'])] * 10)
    sk = 'DemonSkull' if p.get('skulls') else 'null'
    b += '               ItemMap = [CoinsBag,%s,%s,%s,%s,%s,null,null,null,HealthPotion];\n' % ((sk,) * 5)
    if p.get('fires'):
        b += '               SpecialMap = [EternalFire,PrisonCellB,null,null,null,null,null,null,null,null];\n'
    else:
        b += '               SpecialMap = [PrisonCellA,PrisonCellB,null,null,null,null,null,null,null,null];\n'
    for (i, j, col) in D['locks']:
        b += '               DoorLocks.push([%d,%d,"%s"]);\n' % (i, j, col)
    b += '               break;\n'
    setup += b
setup += '         }\n      }\n'
fn.append(setup)
build = ('      private function buildDay(param1:Number) : *\n      {\n'
         '         var _loc2_:Array = null;\n         var _loc3_:int = 0;\n         var _loc4_:Ending = null;\n'
         '         _loc2_ = this.dayData(param1).split(",");\n'
         '         _loc3_ = 0;\n         while(_loc3_ + 5 < _loc2_.length)\n         {\n'
         '            createNode(int(_loc2_[_loc3_]),int(_loc2_[_loc3_ + 1]),int(_loc2_[_loc3_ + 2]),'
         'int(_loc2_[_loc3_ + 3]),int(_loc2_[_loc3_ + 4]),int(_loc2_[_loc3_ + 5]));\n'
         '            if(int(_loc2_[_loc3_ + 5]) == 50)\n            {\n'
         '               _loc4_ = new Ending(int(_loc2_[_loc3_]),int(_loc2_[_loc3_ + 1]),int(_loc2_[_loc3_ + 3]),this);\n'
         '               _loc4_.Secret = true;\n            }\n'
         '            _loc3_ += 6;\n         }\n      }\n')
fn.append(build)
dd = '      private function dayData(param1:Number) : String\n      {\n         switch(param1)\n         {\n'
for d in range(7, 14):
    dd += '            case %d:\n               return "%s";\n' % (d, days[str(d)]['nodes'])
dd += '         }\n         return "";\n      }\n'
fn.append(dd)
# insert the new functions before the class's closing brace
idx = s.rstrip().rfind('}')          # package brace
idx = s.rstrip()[:idx].rstrip().rfind('}')  # class brace
s = s[:idx] + '\n'.join(fn) + '   ' + s[idx:]
wr('Level06.as', s)
print('ok', sorted(os.listdir(OUT)), os.listdir(OUT + '/?13moreDaysAG_fla?'))
