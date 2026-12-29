-- PRELIMINAIRE : jamais charge en jeu, maillages .msh et textures a produire. Genere par config_tf3.py
function data()
return {
	vehicles = {
		{
			name = "mr_extremite.mdl",
			forward = true,
		},
		{
			name = "mr_remorque.mdl",
			forward = true,
		},
		{
			name = "mr_motrice.mdl",
			forward = true,
		},
		{
			name = "mr_motrice.mdl",
			forward = false,
		},
		{
			name = "mr_remorque.mdl",
			forward = false,
		},
		{
			name = "mr_extremite.mdl",
			forward = false,
		},
	},
	name = _("mr6v_name"),
	desc = _("mr6v_desc"),
	filterTags = { "default", },
}
end
