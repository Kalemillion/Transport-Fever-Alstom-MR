"""Script de jeu des deux mods : garde la couleur choisie par le joueur.
Défaut du jeu (relevé le 29/12/2026) : le sélecteur donne parfois un rouge infime mais négatif (-0,000000002) pour les bleus, verts et turquoises ; or un rouge négatif veut dire « pas de couleur », et la rame reprend son bleu d'origine. Le script remet ces valeurs à 0,002, pour les rames du mod seulement. Le jeu renvoie parfois l'ancienne valeur de lui-même (mesuré : 0,6 s et 8,6 s après la correction, sans clic) : les rames déjà corrigées sont donc relues à chaque image.
ecrire(DOSSIER_CONTENT, IDENTIFIANT, CHEMIN_DU_VEHICULE)"""
SCRIPT='''-- Garde la couleur choisie : le sélecteur du jeu donne parfois un rouge infime mais négatif, que le jeu lit comme « pas de couleur ».
-- Écrit par couleur_mod.py. Rien n'est enregistré dans la partie.
local MOD, PAR_IMAGE, MINI = "@MOD@::", 20, 0.002      -- trains relus par image ; plus petite valeur écrite, invisible à l'œil
local liste, rang = {}, 0
local suivies = {}      -- rames déjà corrigées : le jeu peut renvoyer l'ancienne valeur, elles sont relues à chaque image

local function infime(v) return v < 0.0 and v > -0.01 end      -- -1 : pas de couleur choisie, à laisser

local function corriger(e)
	local t = api.engine.getComponent(e, api.type.ComponentType.TRANSPORT_VEHICLE)
	if not t then return end
	local voitures = t.transportVehicleConfig.vehicles
	if #voitures == 0 then return end
	local c = voitures[1].part.color
	local x, y, z = c.x, c.y, c.z
	if not (infime(x) or infime(y) or infime(z)) or x < -0.01 or y < -0.01 or z < -0.01 then return end
	for i = 1, #voitures do
		local p = voitures[i].part
		if string.sub(api.res.modelRep.getName(p.modelId), 1, #MOD) ~= MOD then return end
		if math.abs(p.color.x - x) + math.abs(p.color.y - y) + math.abs(p.color.z - z) > 0.001 then return end      -- rames de couleurs différentes : la commande les peindrait toutes pareil
	end
	suivies[e] = true
	api.cmd.sendCommand(api.cmd.makeEntitySetColorCmd(e, api.type.Vec3f.new(math.max(MINI, x), math.max(MINI, y), math.max(MINI, z))))
end

function data()
	return {
		guiUpdate = function()
			for e in pairs(suivies) do
				if api.engine.entityExists(e) then corriger(e) else suivies[e] = nil end
			end
			for _ = 1, PAR_IMAGE do
				rang = rang + 1
				if rang > #liste then
					liste, rang = api.engine.util.vehicle.getVehiclesByCarrier(api.type["enum"].Carrier.RAIL), 0
					return
				end
				if api.engine.entityExists(liste[rang]) then corriger(liste[rang]) end
			end
		end,
	}
end
'''
def ecrire(content,ident,dossier):
    f=lambda n,s:open(f'{content}/{dossier}/{n}','w',encoding='utf8',newline='\n').write(s)
    f('couleur.script.lua',SCRIPT.replace('@MOD@',ident)); f('couleur.gs.lua','-- Déclare le script ; le jeu trouve seul les fichiers .gs.lua.\nfunction data()\n\treturn {\n\t\tguiUpdateScript = { fileName = "couleur.script@guiUpdate" },\n\t}\nend\n')
