PROGRAM MAIN
VAR
  fbTreuil : FB_Treuil;
END_VAR

fbTreuil(
  xMiseSousTension := GVL_Banc.xMarche,
  xMontee := GVL_Banc.xMontee,
  xDescente := GVL_Banc.xDescente,
  xAcquit := GVL_Banc.xAcquit,
  xDisjoncteurFerme := GVL_Banc.xDisjoncteurFerme,
  xFreinSerre := GVL_Banc.xFreinSerre,
  rUbus := GVL_Banc.rUbus,
  rVitesse := GVL_Banc.rVitesse,
  rTdissipateur := GVL_Banc.rTdissipateur,
  xContacteur => GVL_Banc.xContacteur,
  xPontage => GVL_Banc.xPontage,
  xValidation => GVL_Banc.xValidation,
  xDesserrage => GVL_Banc.xDesserrage,
  xVentilateur => GVL_Banc.xVentilateur,
  rConsigne => GVL_Banc.rConsigne,
  iEtape => GVL_Banc.iEtape,
  xDefSurtension => GVL_Banc.xDefSurtension,
  xDefSousTension => GVL_Banc.xDefSousTension,
  xDefDisjoncteur => GVL_Banc.xDefDisjoncteur,
  xDefTemperature => GVL_Banc.xDefTemperature,
  xDefPrecharge => GVL_Banc.xDefPrecharge,
  xAlarmeTemperature => GVL_Banc.xAlarmeTemperature);
END_PROGRAM
