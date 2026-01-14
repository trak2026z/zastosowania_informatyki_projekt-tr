# Task Manager – aplikacja realtime

## Opis projektu
Aplikacja webowa umożliwiająca zarządzanie projektami oraz zadaniami w czasie rzeczywistym. 
Użytkownicy mogą tworzyć projekty, zapraszać innych użytkowników oraz współdzielić zadania.
Synchronizacja danych pomiędzy klientami realizowana jest z wykorzystaniem WebSocketów.

## Funkcjonalności
- rejestracja i logowanie użytkowników
- tworzenie i usuwanie projektów
- role użytkowników (administrator / członek projektu)
- zaproszenia do projektów z akceptacją lub odrzuceniem
- zarządzanie zadaniami (dodawanie, zmiana statusu)
- synchronizacja danych w czasie rzeczywistym (WebSocket)
- globalne powiadomienia w navbarze

## Technologie
- Backend: Django, Django Channels
- Frontend: Django Templates, JavaScript
- Baza danych: SQLite (dev)
- Komunikacja realtime: WebSocket (Django Channels)

## Architektura
Aplikacja wykorzystuje architekturę klient–serwer. 
Zmiany stanu aplikacji wykonywane są za pomocą żądań HTTP, natomiast aktualizacja interfejsu użytkownika realizowana jest poprzez zdarzenia WebSocket.

### Kanały WebSocket
- kanał projektu: synchronizacja zadań i listy użytkowników
- kanał użytkownika: powiadomienia globalne (zaproszenia)

## Testowanie
Testy funkcjonalne zostały przeprowadzone manualnie. 
Sprawdzono poprawność działania:
- rejestracji i logowania
- zarządzania projektami
- obsługi zaproszeń
- synchronizacji danych w czasie rzeczywistym

## Uruchomienie projektu
1. Utworzenie środowiska wirtualnego
2. Instalacja zależności
3. Migracja bazy danych
4. Uruchomienie serwera Django

## Autorzy
Projekt wykonany w ramach projektu zaliczeniowego.
