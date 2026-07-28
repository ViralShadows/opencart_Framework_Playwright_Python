import pytest
import allure
from pathlib import Path
from playwright.sync_api import sync_playwright
from pygments.styles import default


#----------------------------------------------
#PYTEST _ Playwright test configuration file
#----------------------------------------------
#This file provides:
#1. Command line options like (browser, base URL, Video, screenshots etc)
#2. Hooks to track test results
#3. Fixtures for browser setup and teardown
#4. Screenshot, video and trace attached to Allure reports
#----------------------------------------------------------------------

#-------------------------------------------------------
#step 1: ADD command line options
#-------------------------------------------------------
def pytest_addoption(parser):
    '''
    Adds command line options for test configuration.
    You can override these when running pytest or store defaults in pytest.ini
    '''
    parser.addoption("--browser", default="chromium", help="Browser:chromium, firefox, webkit")
    parser.addoption("--headed", action="store_true", help="Run in headed (visible) mode")
    parser.addoption("--base-url",default = "https://tutorialsninja.com/demo/", help="Base URL for tests")
    parser.addoption("--video", default = "retain-on-failure", help="Record video:on,off,only-on-failure")
    parser.addoption("--screenshot", default="only-on-failure", help="Take screenshot: on, off, only-on-failure")
    parser.addoption("--tracing", default= "retain-on-failure", help="Tracing: on, off, only-on-failure")

#-------------------------------------------------------------------
#step 2 = GET CONFIGURATION VALUE (CMDLINE OR pytest.ini)
#----------------------------------------------------------------------
def get_config_value(config, option_name):
    """
    Helper to read configuration values.
    Tries to get from command line first. otherwise from pytest.ini.
    supports both string and boolean options.
    """
    #Try command line first
    cmd_value = config.getoption(option_name)
    if cmd_value is not None:
        return cmd_value

    # Fallback to pytest.ini
    if option_name == "headed":
        ini_value = config.getini(option_name)
        return ini_value.lower() == "true" if isinstance(ini_value, str) else ini_value
    else:
        return config.getini(option_name)
#-------------------------------------------------------------------
#step 3 = HOOK to track test results (Pass/fail)
#----------------------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    captures the test result (pass/fail/skip) after each test.
    This is used later to decide whether to take screenshots or save traces.
    """
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)
#-------------------------------------------------------------------
#step 4: FIXTURE = Browser context setup
#----------------------------------------------------------------------
@pytest.fixture(scope="function")
def browser_context(request):
    """
    Creates and manages the playwright browser context.
    - Reads configuration (Browser, headed mode, video settings)
    - Starts the Playwright browser
    - Enables video recording if configured.
    - cleans up automatically after each test
    """
    #Read configuration values
    browser_name = get_config_value(request.config, "browser")
    headed_flag = get_config_value(request.config, "headed")
    video_option = get_config_value(request.config, "video")

    print(f" Starting browser: {browser_name}")
    print(f" Headless mode: {not headed_flag} (headed: {headed_flag})")

    #start playwright
    playwright = sync_playwright().start()

    #launch the specified browser
    if browser_name.lower() == "chromium":
        browser = playwright.chromium.launch(headless=not headed_flag)
    elif browser_name.lower() =="firefox":
        browser = playwright.firefox.launch(headless=not headed_flag)
    elif browser_name.lower() == "webkit":
        browser = playwright.webkit.launch(headless=not headed_flag)
    else:
        raise ValueError(f"Unsupported browser: {browser_name}")

    #Create a browser context (optionally with video recording)
    if video_option in ["on", "retain-on-failure"]:
        context = browser.new_context(record_video_dir="reports.videos")
    else:
        context = browser.new_context()

    #Yield the context for use in tests
    yield context

    #clean up after the test
    print(" Closing browser context and stopping playwright...")
    context.close()
    browser.close()
    playwright.stop()
#-------------------------------------------------------------------
#step 5: FIXTURE 2 = PAGE creation and test artifact management
#----------------------------------------------------------------------
@pytest.fixture(scope="function")
def page(request, browser_context):
    '''
    creates a new browser page for each test.
    -Navigates to the base URL
    -starts tracing (if enabled)
    -Captures screenshots, traces, and videos for failed tests.
    -attaches all artifacts to allure report
    '''
    #Read test configuration
    base_url = get_config_value(request.config, "base_url")
    screenshot_option = get_config_value(request.config, "screenshot")
    tracing_option = get_config_value(request.config, "tracing")
    video_option = get_config_value(request.config, "video")
    print(f"Navigating to base URL: {base_url}")

    #Start tracing if enable
    if tracing_option in ["on", "retain-on-failure"]:
        print("Tracing enable - capturing screenshots and actions")
        browser_context.tracing.start(screenshots=True, snapshots=True, sources=True)
    #create and navigate to base url
    page = browser_context.new_page()
    page.goto(base_url)

    #yield the page to the test
    yield page

    # -------------------------------------------------------------------
    # After the test = manage artifacts (screenshots, videos, traces)
    # ----------------------------------------------------------------------
    test_name = request.node.name
    test_failed = hasattr(request.node, "rep_call") and request.node.rep_call.failed
    print(f" Test: '{test_name}' result:{"FAILED" if test_failed else "PASSED"}")

    #save and attach trace
    if tracing_option in ["on", "retain-on-failure"]:
        trace_path = f"reports/traces/{test_name}_trace.zip"
        browser_context.tracing.stop(path = trace_path)
        print(f"Trace saved: {trace_path}")
        #attach trace to allure report if test failed
        #currently ZIP file is not supporting to attach in allure reports
        #if test_failed:
        #   allure.attach.file(
        #        trace_path,
        #        name=f"{test_name}_trace",
        #        attachment_type=allure.attachment_type.ZIP
        #       )
        #       print("Trace attached to allure report")
    #Take screenshot if test failed
    if test_failed and screenshot_option in ["on", "retain-on-failure"]:
        screenshot_path = f"reports/screenshots/{test_name}.png"
        page.screenshot(path=screenshot_path)
        print(f"screenshot saved: {screenshot_path}")
        #attach to allure report
        allure.attach.file(
        screenshot_path,
        name=f"{test_name}_screenshot",
        attachment_type=allure.attachment_type.PNG
        )
        print("Screenshot attached to allure report")

    #Attach video if available and test failed
    if test_failed and video_option in ["on", "retain-on-failure"]:
        video_path = page.video.path() if page.video else None
        if video_path and Path(video_path).exists():
            allure.attach.file(
                video_path,
                name=f"{test_name},video",
                attachment_type=allure.attachment_type.WEBM
            )
            print("Video attached to allure report")
