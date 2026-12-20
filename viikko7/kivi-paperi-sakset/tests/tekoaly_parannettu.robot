*** Settings ***
Documentation    Testaa muistavan tekoälyn siirtovalintaa ja rajallista muistia.

*** Test Cases ***
Torjuu Yleisimman Saksien Jatkosiirron Kivella
    ${ai}=    Create AI With Moves    10    s    k    s    k    s    p    s    s    s    s
    ${move}=    Call Method    ${ai}    anna_siirto
    Should Be Equal As Strings    ${move}    k

Palauttaa Kiven Kun Muistissa Ei Ole Siirtoja
    ${ai}=    Create AI With Moves    3
    ${move}=    Call Method    ${ai}    anna_siirto
    Should Be Equal As Strings    ${move}    k

Palauttaa Kiven Kun Muistissa On Vasta Yksi Siirto
    ${ai}=    Create AI With Moves    3    p
    ${move}=    Call Method    ${ai}    anna_siirto
    Should Be Equal As Strings    ${move}    k

Torjuu Yleisimman Kiven Paperilla
    ${ai}=    Create AI With Moves    3    k    k    k
    ${move}=    Call Method    ${ai}    anna_siirto
    Should Be Equal As Strings    ${move}    p

Torjuu Yleisimman Paperin Saksilla
    ${ai}=    Create AI With Moves    3    p    p    p
    ${move}=    Call Method    ${ai}    anna_siirto
    Should Be Equal As Strings    ${move}    s

Palauttaa Kiven Kun Sakset Ovat Yleisin Seuraava Siirto
    ${ai}=    Create AI With Moves    4    s    s    s    s
    ${move}=    Call Method    ${ai}    anna_siirto
    Should Be Equal As Strings    ${move}    k

Palauttaa Kiven Kun Jatkosiirtojen Maarat Ovat Tasana
    ${ai}=    Create AI With Moves    11    s    k    s    p    s    s    k    s    p    s    s
    ${move}=    Call Method    ${ai}    anna_siirto
    Should Be Equal As Strings    ${move}    k

Palauttaa Kiven Kun Viimeisemmalle Siirrolle Ei Ole Historiaa
    ${ai}=    Create AI With Moves    2    k    p
    ${move}=    Call Method    ${ai}    anna_siirto
    Should Be Equal As Strings    ${move}    k

Unohtaa Vanhimman Siirron Muistin Tullessa Tayteen
    ${ai}=    Create AI With Moves    3    k    p    s    k
    ${move}=    Call Method    ${ai}    anna_siirto
    Should Be Equal As Strings    ${move}    k

*** Keywords ***
Create AI With Moves
    [Arguments]    ${memory_size}    @{moves}
    ${ai_class}=    Evaluate    __import__("runpy").run_path(r"${EXECDIR}/src/tekoaly_parannettu.py")["TekoalyParannettu"]
    ${ai}=    Evaluate    $ai_class(${memory_size})
    FOR    ${move}    IN    @{moves}
        Call Method    ${ai}    aseta_siirto    ${move}
    END
    RETURN    ${ai}
