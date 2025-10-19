from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse, FileResponse
from django.conf import settings
from django.utils import timezone
import json
import os
from datetime import datetime, timedelta
from .forms import CaseSearchForm, CauseListForm
from .scraper_utils import ECourtsScraper
from .models import SearchLog


def home(request):
    search_form = CaseSearchForm()
    cause_list_form = CauseListForm()

    scraper = ECourtsScraper()
    connection_status = scraper.check_connection()

    return render(request, 'scraper/home.html', {
        'search_form': search_form,
        'cause_list_form': cause_list_form,
        'connection_status': connection_status
    })


def search_case(request):
    print("=" * 50)
    print("🔍 SEARCH_CASE function CALLED")
    print(f"📝 Request method: {request.method}")
    print("=" * 50)

    if request.method == 'POST':
        print("📨 POST request received")
        print(f"📦 POST data: {dict(request.POST)}")

        cnr_number = request.POST.get('cnr_number', '').strip()
        case_type = request.POST.get('case_type', '').strip()
        case_number = request.POST.get('case_number', '').strip()
        case_year = request.POST.get('case_year', '').strip()
        check_date_option = request.POST.get('check_date', 'today')

        print(
            f"🎯 Search parameters - CNR: {cnr_number}, Case: {case_type}/{case_number}/{case_year}, Date: {check_date_option}")


        if not cnr_number and not (case_type and case_number and case_year):
            print("❌ Missing search parameters")
            return render(request, 'scraper/error.html', {
                'error_message': 'Please provide either CNR number or Case Type/Number/Year'
            })


        try:
            if check_date_option == 'today':
                target_date = datetime.now().date()
            elif check_date_option == 'tomorrow':
                target_date = (datetime.now() + timedelta(days=1)).date()
            else:
                target_date = datetime.now().date()
        except Exception as e:
            print(f"❌ Date parsing error: {e}")
            target_date = datetime.now().date()

        target_date_str = target_date.strftime('%Y-%m-%d')
        print(f"📅 Checking listing for date: {target_date_str}")


        scraper = ECourtsScraper()
        search_result = scraper.search_case(
            cnr_number=cnr_number if cnr_number else None,
            case_type=case_type if case_type else None,
            case_number=case_number if case_number else None,
            case_year=case_year if case_year else None,
            check_date=target_date_str
        )

        print(f"✅ Search completed: {search_result}")

        try:
            log_entry = SearchLog.objects.create(
                search_type="Case Search",
                parameters=json.dumps({
                    'cnr': cnr_number,
                    'case_type': case_type,
                    'case_number': case_number,
                    'case_year': case_year,
                    'check_date': target_date_str
                }),
                result_count=1 if search_result.get('success') else 0,
                status="Success" if search_result.get('success') else "Failed"
            )
            print(f"📝 Search log created: ID {log_entry.id}")
        except Exception as e:
            print(f"❌ Error creating search log: {e}")

        print("🎉 Rendering search results page...")
        return render(request, 'scraper/search_results.html', {
            'search_result': search_result,
            'search_date': target_date_str,
            'search_type': 'case_search',
            'search_params': {
                'cnr_number': cnr_number,
                'case_type': case_type,
                'case_number': case_number,
                'case_year': case_year
            }
        })

    print("❌ Not a POST request - redirecting to home")
    return redirect('home')


def download_cause_list(request):
    print("=" * 50)
    print("📥 DOWNLOAD_CAUSE_LIST function CALLED")
    print(f"📝 Request method: {request.method}")
    print("=" * 50)

    if request.method == 'POST':
        print("📨 POST request received")
        print(f"📦 POST data: {dict(request.POST)}")

        court_complex = request.POST.get('court_complex', '').strip()
        date_type = request.POST.get('date_type', 'today')

        print(f"🎯 Cause list parameters - Court: {court_complex}, Date: {date_type}")

        if not court_complex:
            print("❌ Missing court complex parameter")
            return render(request, 'scraper/error.html', {
                'error_message': 'Please select a court complex'
            })


        try:
            if date_type == 'today':
                target_date = datetime.now().date()
            elif date_type == 'tomorrow':
                target_date = (datetime.now() + timedelta(days=1)).date()
            else:
                target_date = datetime.now().date()
        except Exception as e:
            print(f"❌ Date parsing error: {e}")
            target_date = datetime.now().date()

        target_date_str = target_date.strftime('%Y-%m-%d')
        print(f"📅 Downloading cause list for date: {target_date_str}")


        scraper = ECourtsScraper()
        cause_list_result = scraper.download_cause_list(court_complex, target_date_str)

        print(f"✅ Cause list download result: {cause_list_result}")

        try:
            log_entry = SearchLog.objects.create(
                search_type="Cause List Download",
                parameters=json.dumps({
                    'court_complex': court_complex,
                    'date': target_date_str
                }),
                result_count=cause_list_result.get('cases_count', 0) if cause_list_result.get('success') else 0,
                status="Success" if cause_list_result.get('success') else "Failed"
            )
            print(f"📝 Cause list log created: ID {log_entry.id}")
        except Exception as e:
            print(f"❌ Error creating cause list log: {e}")

        print("🎉 Rendering cause list results page...")
        return render(request, 'scraper/cause_list_results.html', {
            'cause_list_result': cause_list_result,
            'search_date': target_date_str,
            'search_type': 'cause_list',
            'court_complex': court_complex
        })

    print("❌ Not a POST request - redirecting to home")
    return redirect('home')


def download_case_pdf(request):
    print("🔄 DOWNLOAD_CASE_PDF function called")

    case_data_json = request.GET.get('case_data')
    if case_data_json:
        try:
            case_data = json.loads(case_data_json)
            print(f"📄 Downloading PDF for case: {case_data.get('case_details', {}).get('case_number', 'Unknown')}")

            scraper = ECourtsScraper()
            pdf_result = scraper.download_case_pdf(case_data)

            if pdf_result.get('success'):
                filepath = pdf_result['filepath']
                filename = pdf_result['filename']

                if os.path.exists(filepath):
                    print(f"✅ PDF exists, serving download: {filename}")


                    with open(filepath, 'rb') as pdf:
                        response = HttpResponse(
                            pdf.read(),
                            content_type='application/pdf'
                        )
                        response['Content-Disposition'] = f'attachment; filename="{filename}"'
                        response['Content-Type'] = 'application/pdf'
                        return response
                else:
                    print("❌ PDF file not found")
                    return HttpResponse("PDF file not found", status=404)
            else:
                print(f"❌ PDF generation failed: {pdf_result.get('error')}")
                return HttpResponse(f"PDF download failed: {pdf_result.get('error')}", status=400)

        except Exception as e:
            print(f"❌ Error in PDF download: {e}")
            return HttpResponse(f"PDF download error: {str(e)}", status=500)

    print("❌ No case data provided")
    return HttpResponse("No case data provided", status=400)


def download_cause_list_file(request):

    print("🔄 DOWNLOAD_CAUSE_LIST_FILE function called")

    filename = request.GET.get('filename')
    if filename:
        try:
            file_path = os.path.join('media', 'cause_lists', filename)
            print(f"📂 Requested cause list file: {file_path}")
            print(f"📂 File exists: {os.path.exists(file_path)}")

            if os.path.exists(file_path):
                print("✅ File exists, serving download...")


                with open(file_path, 'rb') as file:
                    response = HttpResponse(
                        file.read(),
                        content_type='application/json'
                    )
                    response['Content-Disposition'] = f'attachment; filename="{filename}"'
                    return response
            else:
                print("❌ Cause list file not found")
                return HttpResponse("Cause list file not found", status=404)

        except Exception as e:
            print(f"❌ Error serving cause list file: {e}")
            return HttpResponse(f"File download error: {str(e)}", status=500)

    print("❌ No filename provided")
    return HttpResponse("No filename provided", status=400)


def search_logs(request):
    logs = SearchLog.objects.all().order_by('-timestamp')


    for log in logs:
        try:
            log.parsed_params = json.loads(log.parameters)
        except:
            log.parsed_params = {}

    return render(request, 'scraper/logs.html', {'logs': logs})


def api_search_case(request):

    if request.method == 'GET':
        cnr_number = request.GET.get('cnr', '').strip()
        case_type = request.GET.get('case_type', '').strip()
        case_number = request.GET.get('case_number', '').strip()
        case_year = request.GET.get('case_year', '').strip()
        date_option = request.GET.get('date', 'today')


        if date_option == 'today':
            target_date = datetime.now().strftime('%Y-%m-%d')
        elif date_option == 'tomorrow':
            target_date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            target_date = datetime.now().strftime('%Y-%m-%d')


        scraper = ECourtsScraper()
        result = scraper.search_case(
            cnr_number=cnr_number if cnr_number else None,
            case_type=case_type if case_type else None,
            case_number=case_number if case_number else None,
            case_year=case_year if case_year else None,
            check_date=target_date
        )

        return JsonResponse(result)

    return JsonResponse({'error': 'GET method required'})


def api_download_cause_list(request):
    if request.method == 'GET':
        court_complex = request.GET.get('court_complex', '').strip()
        date_option = request.GET.get('date', 'today')

        if not court_complex:
            return JsonResponse({'error': 'Court complex required'})


        if date_option == 'today':
            target_date = datetime.now().strftime('%Y-%m-%d')
        elif date_option == 'tomorrow':
            target_date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            target_date = datetime.now().strftime('%Y-%m-%d')


        scraper = ECourtsScraper()
        result = scraper.download_cause_list(court_complex, target_date)

        return JsonResponse(result)

    return JsonResponse({'error': 'GET method required'})



def api_states(request):
    return JsonResponse({'states': []})


def api_districts(request):
    return JsonResponse({'districts': []})


def api_complexes(request):
    return JsonResponse({'complexes': []})