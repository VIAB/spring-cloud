# AGENTS.md

## Cursor Cloud specific instructions

### What this repo is
This is the **"LX Spring Cloud Learning"** training project. The actual source is shipped
**inside `Spring Cloud.zip` / `Spring Cloud.rar`** at the repo root (the only tracked content
besides `README.md`). The VM update script extracts the zip into `/workspace/Spring Cloud/`
(a Maven multi-module project). That extracted directory is git-ignored — edit/commit the
archive or treat the extracted tree as a disposable working copy.

It is a **training skeleton**, not a finished product:
- Modules `auth`, `dashboard`, `history-service` contain real `@SpringBootApplication` code
  but ship **empty `<dependencies>`** on purpose — students add the Spring Cloud starters.
  These three therefore **fail to compile by design**; this is NOT an environment problem.
- Most other modules (`eureka`, `zuul`, `config-server`, `account-service`, etc.) are empty
  stub classes with no `main`, so **no service boots end-to-end as committed**.
- There are **no automated tests** and **no lint configuration**.

### Toolchain (already installed in the VM image / snapshot)
- **JDK 8** (Temurin) at `/opt/java/current`, **Maven 3.9** at `/opt/maven`.
- `/usr/local/bin/mvn` is a wrapper that pins `JAVA_HOME=/opt/java/current`. This is
  **required**: Spring Boot 1.5.2 / Spring Cloud Camden do **not** build on the system's
  default Java 21. Always build through this `mvn` (don't bypass it with a different JDK).
- Interactive shells also get `JAVA_HOME`/PATH for JDK 8 + Maven via `~/.bashrc`.

### Build (the core dev workflow)
```bash
cd "Spring Cloud"            # note the space in the directory name
mvn -B -ntp -DskipTests compile      # stops at the first by-design failure (auth)
mvn -B -ntp -fae -DskipTests compile # -fae = compile every module; 10/13 succeed
```
A full `mvn install` fails at `auth`/`dashboard`/`history-service` — expected (see above).

### Running a service
Nothing runs unmodified. To run a module you must first complete its exercise (add the
right starter dependency + annotations). Verified example: adding `spring-boot-starter-web`
+ the `spring-boot-maven-plugin` to `AuthService/pom.xml` lets `mvn spring-boot:run` boot it
on port 8500 (context `/uaa`). Do this only as a throwaway demo — do not commit skeleton fixes.
