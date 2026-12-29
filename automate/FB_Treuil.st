(* Commande et sécurités d'un treuil entraîné par variateur.
   Etapes : 0 arrêt, 1 précharge, 2 prêt, 3 magnétisation, 4 desserrage du frein,
            5 marche, 6 arrêt sur rampe, 7 serrage du frein, 9 défaut *)
FUNCTION_BLOCK FB_Treuil
VAR_INPUT
  xMiseSousTension : BOOL;
  xMontee : BOOL;
  xDescente : BOOL;
  xAcquit : BOOL;
  xDisjoncteurFerme : BOOL;
  xFreinSerre : BOOL;
  rUbus : LREAL;
  rVitesse : LREAL;
  rTdissipateur : LREAL;
END_VAR
VAR_OUTPUT
  xContacteur : BOOL;
  xPontage : BOOL;
  xValidation : BOOL;
  xDesserrage : BOOL;
  xVentilateur : BOOL;
  rConsigne : LREAL;
  iEtape : INT;
  xDefSurtension : BOOL;
  xDefSousTension : BOOL;
  xDefDisjoncteur : BOOL;
  xDefTemperature : BOOL;
  xDefPrecharge : BOOL;
  xAlarmeTemperature : BOOL;
END_VAR
VAR
  tonPrecharge : TON;
  tonMagnetisation : TON;
  tonSerrage : TON;
  trigAcquit : R_TRIG;
  xArme : BOOL := TRUE;
  xCause : BOOL;
  xDefaut : BOOL;
  rVitesseMax : LREAL := 157.0;
  rUmax : LREAL := 750.0;
  rUmin : LREAL := 400.0;
  rUpret : LREAL := 510.0;
  rTalarme : LREAL := 85.0;
  rTdeclenchement : LREAL := 100.0;
END_VAR

trigAcquit(CLK := xAcquit);

(* Surveillances : chaque défaut est mémorisé jusqu'à l'acquittement *)
IF rUbus > rUmax THEN xDefSurtension := TRUE; END_IF;
IF iEtape >= 2 AND iEtape <= 7 AND rUbus < rUmin THEN xDefSousTension := TRUE; END_IF;
IF iEtape >= 1 AND iEtape <= 7 AND NOT xDisjoncteurFerme THEN xDefDisjoncteur := TRUE; END_IF;
IF rTdissipateur > rTdeclenchement THEN xDefTemperature := TRUE; END_IF;
xAlarmeTemperature := rTdissipateur > rTalarme;
tonPrecharge(IN := iEtape = 1, PT := T#3s);
IF tonPrecharge.Q THEN xDefPrecharge := TRUE; END_IF;

(* Acquittement refusé tant qu'une cause est encore présente *)
xCause := (rUbus > rUmax) OR (rTdissipateur > rTalarme) OR (NOT xDisjoncteurFerme);
IF trigAcquit.Q AND NOT xCause THEN
  xDefSurtension := FALSE;
  xDefSousTension := FALSE;
  xDefDisjoncteur := FALSE;
  xDefTemperature := FALSE;
  xDefPrecharge := FALSE;
END_IF;
xDefaut := xDefSurtension OR xDefSousTension OR xDefDisjoncteur OR xDefTemperature OR xDefPrecharge;

(* Après un défaut, l'opérateur doit relâcher les boutons avant de repartir *)
IF xDefaut THEN
  xArme := FALSE;
ELSIF NOT xMontee AND NOT xDescente THEN
  xArme := TRUE;
END_IF;

tonMagnetisation(IN := iEtape = 3, PT := T#200ms);
tonSerrage(IN := iEtape = 7 AND xFreinSerre, PT := T#100ms);

IF xDefaut THEN
  iEtape := 9;
ELSIF iEtape <> 0 AND iEtape <> 9 AND NOT xMiseSousTension AND iEtape <= 2 THEN
  iEtape := 0;
ELSE
  CASE iEtape OF
    0: IF xMiseSousTension AND xDisjoncteurFerme THEN iEtape := 1; END_IF;
    1: IF rUbus > rUpret THEN iEtape := 2; END_IF;
    2: IF xArme AND (xMontee XOR xDescente) THEN iEtape := 3; END_IF;
    3: IF tonMagnetisation.Q THEN iEtape := 4; END_IF;
    4: IF NOT xFreinSerre THEN iEtape := 5; END_IF;
    5: IF NOT xMiseSousTension OR NOT (xMontee XOR xDescente) THEN iEtape := 6; END_IF;
    6: IF ABS(rVitesse) < 2.0 THEN iEtape := 7; END_IF;
    7: IF tonSerrage.Q THEN iEtape := 2; END_IF;
    9: iEtape := 0;
  END_CASE;
END_IF;

(* Sorties. En défaut : couple coupé, frein serré, contacteur ouvert, ventilation maintenue *)
xContacteur := iEtape >= 1 AND iEtape <= 7;
xPontage := iEtape >= 2 AND iEtape <= 7;
xValidation := iEtape >= 3 AND iEtape <= 7;
xDesserrage := iEtape >= 4 AND iEtape <= 6;
xVentilateur := iEtape <> 0 OR rTdissipateur > 45.0;
rConsigne := 0.0;
IF iEtape = 5 THEN
  IF xMontee THEN rConsigne := rVitesseMax; ELSE rConsigne := -rVitesseMax; END_IF;
END_IF;
END_FUNCTION_BLOCK
