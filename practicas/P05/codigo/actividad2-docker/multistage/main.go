package main

import (
    "fmt"
    "log"
    "net/http"
)

func main() {
    http.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
        fmt.Fprintln(w, "Hola desde Docker Multi-stage - ESCOM IPN")
    })
    log.Println("Servidor iniciado en puerto 8080")
    log.Fatal(http.ListenAndServe(":8080", nil))
}
