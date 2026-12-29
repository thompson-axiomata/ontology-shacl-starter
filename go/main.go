// Thompson Axiomata LLC — Brent Alexander Thompson

// Check action requests against the ontology through an Oxigraph server.
// Start one with: docker run --rm -p 7878:7878 ghcr.io/oxigraph/oxigraph serve --bind 0.0.0.0:7878
// Then, from the repository root: go run ./go/main.go examples/*.ttl
package main

import (
	"bytes"
	"encoding/csv"
	"fmt"
	"io"
	"log"
	"net/http"
	"net/url"
	"os"
	"strings"
)

const (
	core      = "urn:axiomata:core"
	candidate = "urn:axiomata:candidate"
)

func server() string {
	if s := os.Getenv("OXIGRAPH_URL"); s != "" {
		return strings.TrimRight(s, "/")
	}
	return "http://localhost:7878"
}

func send(method, path, contentType string, body []byte) ([]byte, error) {
	req, err := http.NewRequest(method, server()+path, bytes.NewReader(body))
	if err != nil {
		return nil, err
	}
	if contentType != "" {
		req.Header.Set("Content-Type", contentType)
	}
	req.Header.Set("Accept", "text/csv")
	res, err := http.DefaultClient.Do(req)
	if err != nil {
		return nil, err
	}
	defer res.Body.Close()
	out, err := io.ReadAll(res.Body)
	if err == nil && res.StatusCode >= 300 {
		err = fmt.Errorf("%s %s: %s %s", method, path, res.Status, out)
	}
	return out, err
}

// put replaces one named graph with the contents of a Turtle file.
func put(graph, file string) error {
	data, err := os.ReadFile(file)
	if err != nil {
		return err
	}
	_, err = send("PUT", "/store?graph="+url.QueryEscape(graph), "text/turtle", data)
	return err
}

// rows runs a query file over the given graphs only.
func rows(file string, graphs ...string) ([][]string, error) {
	query, err := os.ReadFile(file)
	if err != nil {
		return nil, err
	}
	out, err := send("POST", "/query?"+url.Values{"default-graph-uri": graphs}.Encode(), "application/sparql-query", query)
	if err != nil {
		return nil, err
	}
	table, err := csv.NewReader(bytes.NewReader(out)).ReadAll()
	if err != nil || len(table) == 0 {
		return nil, err
	}
	return table[1:], nil // skip the header
}

func check(file string) ([][]string, error) {
	if err := put(candidate, file); err != nil {
		return nil, err
	}
	// The request sits in its own graph and is removed after the check.
	defer send("DELETE", "/store?graph="+url.QueryEscape(candidate), "", nil)
	if messages, err := rows("queries/proposal.rq", candidate); err != nil || len(messages) > 0 {
		return messages, err
	}
	return rows("queries/gate.rq", core, candidate)
}

func main() {
	if err := put(core, "ontology/core.ttl"); err != nil {
		log.Fatal(err)
	}
	assets, err := rows("queries/assets.rq", core)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println("Registered assets:")
	for _, row := range assets {
		fmt.Println("  " + strings.Join(row, "  "))
	}
	for _, file := range os.Args[1:] {
		messages, err := check(file)
		if err != nil {
			log.Fatal(err)
		}
		verdict := "ACCEPTED"
		if len(messages) > 0 {
			verdict = "QUARANTINED"
		}
		fmt.Printf("%s: %s\n", file, verdict)
		for _, row := range messages {
			fmt.Println("  - " + row[0])
		}
	}
}
