{attribute 'qualified_only'}
VAR_GLOBAL
	// Ecrites par le banc Python
	xMarche : BOOL;
	xMontee : BOOL;
	xDescente : BOOL;
	xAcquit : BOOL;
	xDisjoncteurFerme : BOOL;
	xFreinSerre : BOOL := TRUE;
	rUbus : LREAL;
	rVitesse : LREAL;
	rTdissipateur : LREAL := 30.0;
	// Lues par le banc Python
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
