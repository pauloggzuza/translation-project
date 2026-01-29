from argostranslate import translate
langs = translate.get_installed_languages()
print("InstalledCount=", len(langs))
print("InstalledLanguages=", ",".join([l.code for l in langs]))
