from paths import ROOT,SOURCE
import subprocess,sys
if not (SOURCE/'urls.json').exists():raise SystemExit('Run scripts/sync_source.py first.')
for name in ['convert','native_home','native_blog','native_projects','native_services','finalize','repair_responsive_content','update_navigation','remove_button_arrows','restore_live_footer','refine_page_layouts','normalize_content_layouts','refine_content_groups','normalize_typography','reconcile_heading_structure','refine_requested_pages','rebuild_about','refine_service_pages','refine_static_services','refine_service_heroes','refine_shared_footer','refine_footer_actions','repair_static_visuals','refine_project_details','refine_editorial_heroes','finalize_visual_assets','refine_body_alignment','refine_site_rhythm','redesign_solution_pages','refine_cinematic_heroes','refine_editorial_sections','finalize_editorial_media','refine_requested_alignment']:
 subprocess.run([sys.executable,str(ROOT/'scripts'/f'{name}.py')],cwd=ROOT,check=True)
