# TODO - Suppression des comptes employés par l'admin

## Étapes à compléter:

- [x] 1. Créer le template de confirmation de suppression (employee_confirm_delete.html)
- [x] 2. Ajouter la vue employee_delete dans views.py
- [x] 3. Ajouter le chemin URL dans urls.py
- [x] 4. Ajouter le bouton supprimer dans employee_list.html
- [x] 5. Ajouter le bouton supprimer dans employee_detail.html

## Résumé des modifications:

1. **Nouveaux fichiers créés:**
   - `bank_app/templates/employees/employee_confirm_delete.html` - Template de confirmation de suppression

2. **Fichiers modifiés:**
   - `bank_app/views.py` - Ajout de la vue `employee_delete`
   - `bank_app/urls.py` - Ajout du chemin URL pour la suppression
   - `bank_app/templates/employees/employee_list.html` - Bouton supprimer dans la liste
   - `bank_app/templates/employees/employee_detail.html` - Bouton supprimer dans les détails

