use calamine::{open_workbook, Data, Reader, Xlsx};
use kodama::{linkage, Method};
use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList};
use std::collections::HashSet;

#[pyfunction]
fn ex_matrix(py: Python, path: &str) -> PyResult<PyObject> {
    // Освобождаем GIL на время чтения Excel
    let data = py.allow_threads(|| -> PyResult<Vec<(String, String, usize)>> {
        let mut wb: Xlsx<_> = open_workbook(path)
            .map_err(|e| PyErr::new::<pyo3::exceptions::PyIOError, _>(format!("{}", e)))?;

        let sheet = wb
            .sheet_names()
            .first()
            .ok_or_else(|| PyErr::new::<pyo3::exceptions::PyValueError, _>("Пустой файл"))?
            .clone();
        let range = wb
            .worksheet_range(&sheet)
            .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(format!("{}", e)))?;

        let mut rows = range.rows();
        let header: Vec<String> = rows
            .next()
            .ok_or_else(|| PyErr::new::<pyo3::exceptions::PyValueError, _>("Нет заголовков"))?
            .iter()
            .map(|c| c.to_string())
            .collect();

        let species_idx = header
            .iter()
            .position(|h| {
                let l = h.to_lowercase();
                l.contains("species") || l.contains("вид")
            })
            .unwrap_or(0);

        let mut territories: Vec<(String, HashSet<String>, usize)> = Vec::new();
        for (i, name) in header.iter().enumerate() {
            if i != species_idx {
                territories.push((name.clone(), HashSet::new(), 0));
            }
        }

        for row in rows {
            if row.is_empty() {
                continue;
            }
            // Безопасное чтение: если строка короче, чем species_idx, пропускаем
            let species = match row.get(species_idx) {
                Some(c) => c.to_string(),
                None => continue,
            };
            if species.trim().is_empty() {
                continue;
            }

            let mut k = 0;
            for (i, cell) in row.iter().enumerate() {
                if i == species_idx {
                    continue;
                }
                if k >= territories.len() {
                    break;
                }
                let v = match cell {
                    Data::Int(n) => *n as f64,
                    Data::Float(f) => *f,
                    Data::String(s) if s == "+" => 1.0,
                    _ => 0.0,
                };
                if v > 0.0 {
                    territories[k].1.insert(species.clone());
                    territories[k].2 += 1;
                }
                k += 1;
            }
        }

        // Возвращаем плоские данные (без Python-объектов)
        let result: Vec<(String, String, usize)> = territories
            .into_iter()
            .map(|(name, set, count)| {
                let mut v: Vec<String> = set.into_iter().collect();
                v.sort();
                (name, v.join(", "), count)
            })
            .collect();

        Ok(result)
    })?;

    // Под GIL — только упаковка в Python-объекты
    let result = PyList::empty_bound(py);
    for (name, species, count) in data {
        let d = PyDict::new_bound(py);
        d.set_item("Territories", name)?;
        d.set_item("Species", species)?;
        d.set_item("Count", count)?;
        result.append(d)?;
    }
    Ok(result.into())
}

#[pyfunction]
fn flora_matrix(
    py: Python,
    territories: Vec<String>,
    species_lists: Vec<Vec<String>>,
) -> PyResult<(Vec<String>, Vec<Vec<usize>>)> {
    py.allow_threads(|| {
        let n = territories.len();
        let sets: Vec<HashSet<&String>> =
            species_lists.iter().map(|l| l.iter().collect()).collect();
        let mut matrix = vec![vec![0usize; n]; n];
        for i in 0..n {
            for j in 0..n {
                matrix[i][j] = sets[i].intersection(&sets[j]).count();
            }
        }
        Ok((territories, matrix))
    })
}

#[pyfunction]
fn jaccard_distances(py: Python, matrix: Vec<Vec<usize>>) -> PyResult<Vec<Vec<f64>>> {
    // Освобождаем GIL на время расчёта расстояний
    py.allow_threads(|| {
        let n = matrix.len();
        let totals: Vec<usize> = (0..n).map(|i| matrix[i][i]).collect();
        let mut dist = vec![vec![0.0f64; n]; n];
        for i in 0..n {
            for j in 0..n {
                let c = matrix[i][j];
                let u = totals[i] + totals[j] - c;
                dist[i][j] = if u == 0 {
                    0.0
                } else {
                    1.0 - c as f64 / u as f64
                };
            }
        }
        Ok(dist)
    })
}

#[pyfunction]
fn compute_linkage(py: Python, dist: Vec<Vec<f64>>, method_str: &str) -> PyResult<Vec<[f64; 4]>> {
    let method = match method_str.to_lowercase().as_str() {
        "ward" => Method::Ward,
        "average" => Method::Average,
        "complete" => Method::Complete,
        "single" => Method::Single,
        _ => Method::Average,
    };

    py.allow_threads(|| {
        let n = dist.len();
        if n < 2 {
            return Ok(Vec::new());
        }
        let mut cond = Vec::with_capacity(n * (n - 1) / 2);
        for i in 0..n {
            for j in (i + 1)..n {
                cond.push(dist[i][j]);
            }
        }
        let dend = linkage(&mut cond, n, method);
        let steps: Vec<[f64; 4]> = dend
            .steps()
            .iter()
            .map(|s| {
                [
                    s.cluster1 as f64,
                    s.cluster2 as f64,
                    s.dissimilarity,
                    s.size as f64,
                ]
            })
            .collect();
        Ok(steps)
    })
}

#[pymodule]
fn flora_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(ex_matrix, m)?)?;
    m.add_function(wrap_pyfunction!(flora_matrix, m)?)?;
    m.add_function(wrap_pyfunction!(jaccard_distances, m)?)?;
    m.add_function(wrap_pyfunction!(compute_linkage, m)?)?;
    Ok(())
}