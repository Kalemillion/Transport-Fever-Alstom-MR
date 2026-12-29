-- PRELIMINAIRE : jamais charge en jeu, maillages .msh et textures a produire. Genere par config_tf3.py
function data()
return {
	vehicles = {
		{
			name = "mrv_extremite.mdl",
			forward = true,
		},
		{
			name = "mrv_remorque.mdl",
			forward = true,
		},
		{
			name = "mrv_extremite.mdl",
			forward = false,
		},
	},
	name = _("mrv_name"),
	desc = _("mrv_desc"),
	filterTags = { "default", },
}
end
