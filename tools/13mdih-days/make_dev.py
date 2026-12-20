"""Turn the mod import folder into the dev build folder: New Game starts on GameData.DevDay
(default 7, FlashVar rtDay overrides) with a full loadout, plus ExternalInterface test hooks."""
import shutil
SRC='decompiled/scripts'; IMP='imp'; DBG='impdbg'
shutil.rmtree(DBG, ignore_errors=True); shutil.copytree(IMP, DBG); shutil.copy(SRC+'/GameData.as', DBG)
def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert a in s, a[:60]; s=s.replace(a,b,1)
    open(path,'w').write(s)
edit(DBG+'/GameData.as', [
 ('      public var xLog:Array;\n','      public var xLog:Array;\n\n      public static var DevDay:Number = 7;\n'),
 ('         this.FogOfWarJ = [];\n      }','''         this.FogOfWarJ = [];
         if(GameData.DevDay > 1)
         {
            this.cLevel = GameData.DevDay;
            this.MapActive = true;
            this.Coins = 500;
            this.HasGun = [true,true,true,true,true,true];
            this.Ammo = [999999,200,200,200,400,400,400];
         }
      }''')])
edit(DBG+'/GameInstance.as', [
 ('   import gdk.game.gGame;\n','   import gdk.game.gGame;\n   import flash.external.ExternalInterface;\n'),
 ('      public var controller:WalkController;\n','      public var controller:WalkController;\n\n      public var rtFrame:Number = 0;\n'),
 ('         g.Game = this;\n','''         g.Game = this;
         try
         {
            if(stage.loaderInfo.parameters["rtDay"])
            {
               GameData.DevDay = int(stage.loaderInfo.parameters["rtDay"]);
            }
         }
         catch(e:Error)
         {
         }
'''),
 ('         this.controller.mouseEnabled = false;\n      }\n','''         this.controller.mouseEnabled = false;
         this.rtHooks();
      }

      private function rtHooks() : *
      {
         try
         {
            if(!ExternalInterface.available)
            {
               return;
            }
            ExternalInterface.addCallback("rtState",this.rtState);
            ExternalInterface.addCallback("rtGo",this.rtGo);
            ExternalInterface.addCallback("rtQuest",this.rtQuest);
            ExternalInterface.addCallback("rtStats",this.rtStats);
            ExternalInterface.call("rtHookReady");
         }
         catch(e:Error)
         {
         }
      }

      public function rtState() : Object
      {
         var o:Object = {"day":g.cGame ? g.cGame.cLevel : 0,"inLevel":this.cLevel != null};
         if(this.cLevel)
         {
            o.actionsToDo = this.cLevel.ActionsToDo;
            o.actionsTotal = this.cLevel.ActionsTotal;
            o.i = Math.floor(this.controller.coords.x / Setup.TileW);
            o.j = Math.floor(this.controller.coords.y / Setup.TileH);
         }
         return o;
      }

      public function rtGo(param1:Number, param2:Number) : *
      {
         this.controller.coords = new Point3D(Setup.TileW * (param1 + 0.5),Setup.TileH * (param2 + 0.5),30);
         if(this.cLevel)
         {
            this.cLevel.loadZone(this.cLevel.getNode(param1,param2).zid);
         }
      }

      public function rtQuest() : *
      {
         if(!this.cLevel)
         {
            return;
         }
         this.cLevel.ActionsToDo = 0;
         if(g.PortalKeeper)
         {
            g.PortalKeeper.destroyPortalKeeper();
         }
      }

      public function rtStats() : Object
      {
         return {"frame":this.rtFrame,"avgMs":0,"tris":-1};
      }
'''),
 ('         this.scene.calculate();\n','         ++this.rtFrame;\n         this.scene.calculate();\n')])
print('dev folder ready')
