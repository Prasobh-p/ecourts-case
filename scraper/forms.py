from django import forms


class CaseSearchForm(forms.Form):


    DATE_CHOICES = [
        ('today', 'Today'),
        ('tomorrow', 'Tomorrow'),
    ]


    cnr_number = forms.CharField(
        required=False,
        max_length=50,
        label="CNR Number",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter CNR number (e.g., KERLA010001232024)',
            'autocomplete': 'off'
        }),
        help_text="Unique Case Number Recognition number"
    )


    case_type = forms.CharField(
        required=False,
        max_length=20,
        label="Case Type",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., CR, CS, OP, MCA, RP',
            'autocomplete': 'off'
        }),
        help_text="Case type code (CR for Criminal, CS for Civil, etc.)"
    )

    case_number = forms.CharField(
        required=False,
        max_length=50,
        label="Case Number",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., 12345',
            'autocomplete': 'off'
        })
    )

    case_year = forms.CharField(
        required=False,
        max_length=10,
        label="Case Year",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., 2024',
            'autocomplete': 'off'
        })
    )


    check_date = forms.ChoiceField(
        choices=DATE_CHOICES,
        initial='today',
        label="Check Listing For",
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        })
    )

    def clean(self):

        cleaned_data = super().clean()

        cnr_number = cleaned_data.get('cnr_number')
        case_type = cleaned_data.get('case_type')
        case_number = cleaned_data.get('case_number')
        case_year = cleaned_data.get('case_year')


        if cnr_number:

            if case_type or case_number or case_year:
                raise forms.ValidationError(
                    "Please provide either CNR number OR Case Type/Number/Year, not both."
                )
        else:

            if not (case_type and case_number and case_year):
                raise forms.ValidationError(
                    "Please provide either CNR number OR all of Case Type, Case Number, and Case Year."
                )

        return cleaned_data

    def clean_cnr_number(self):

        cnr_number = self.cleaned_data.get('cnr_number')
        if cnr_number:

            if len(cnr_number) < 10:
                raise forms.ValidationError("CNR number seems too short. Please check the format.")
        return cnr_number

    def clean_case_year(self):

        case_year = self.cleaned_data.get('case_year')
        if case_year:
            try:
                year = int(case_year)
                current_year = 2024
                if year < 1900 or year > current_year:
                    raise forms.ValidationError(f"Please enter a valid year between 1900 and {current_year}.")
            except ValueError:
                raise forms.ValidationError("Please enter a valid year.")
        return case_year


class CauseListForm(forms.Form):


    COURT_COMPLEX_CHOICES = [
        ('complex1', 'District Court Complex, Ernakulam'),
        ('complex2', 'Family Court Complex, Kochi'),
        ('complex3', 'Motor Accident Claims Tribunal, Ernakulam'),
        ('complex4', 'Chief Judicial Magistrate Court, Ernakulam'),
        ('complex5', 'Additional District Court, Ernakulam'),
    ]

    DATE_CHOICES = [
        ('today', 'Today'),
        ('tomorrow', 'Tomorrow'),
    ]

    court_complex = forms.ChoiceField(
        choices=COURT_COMPLEX_CHOICES,
        label="Court Complex",
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'court_complex_select'
        }),
        help_text="Select the court complex to download cause list"
    )

    date_type = forms.ChoiceField(
        choices=DATE_CHOICES,
        initial='today',
        label="Date",
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        })
    )


class AdvancedSearchForm(forms.Form):


    COURT_CHOICES = [
        ('', 'All Courts'),
        ('DISTRICT', 'District Courts'),
        ('HIGH_COURT', 'High Court'),
        ('SUPREME_COURT', 'Supreme Court'),
        ('TRIBUNAL', 'Tribunals'),
    ]

    CASE_TYPE_CHOICES = [
        ('', 'All Types'),
        ('CR', 'Criminal'),
        ('CS', 'Civil Suit'),
        ('OP', 'Original Petition'),
        ('MCA', 'Motor Accident Claims'),
        ('RP', 'Review Petition'),
        ('WA', 'Writ Appeal'),
    ]

    court_type = forms.ChoiceField(
        choices=COURT_CHOICES,
        required=False,
        label="Court Type",
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )

    case_type_filter = forms.ChoiceField(
        choices=CASE_TYPE_CHOICES,
        required=False,
        label="Case Type Filter",
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )

    party_name = forms.CharField(
        required=False,
        max_length=100,
        label="Party Name",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search by party name...'
        })
    )

    date_from = forms.DateField(
        required=False,
        label="From Date",
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )

    date_to = forms.DateField(
        required=False,
        label="To Date",
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )


class BulkSearchForm(forms.Form):


    case_list = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 6,
            'placeholder': 'Enter one case per line in format: CASE_TYPE CASE_NUMBER/YEAR\nExample:\nCR 12345/2024\nCS 6789/2023\nOP 123/2024'
        }),
        help_text="Enter one case per line. Format: CASE_TYPE CASE_NUMBER/YEAR",
        label="Case List"
    )

    check_date = forms.ChoiceField(
        choices=CaseSearchForm.DATE_CHOICES,
        initial='today',
        label="Check Listing For",
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        })
    )


