%bcond_with 32bit

Name:           bzip2
Version:        1.0.8
Release:        1%{?dist}

Summary:        High-performance data compression utility
Summary(ru):    Высокопроизводительная утилита сжатия данных

License:        BSD-4-Clause
URL:            https://www.sourceware.org/bzip2

Source0:        https://sourceware.org/pub/bzip2/%{name}-%{version}.tar.gz
Patch0:         %{name}-%{version}-install_docs-1.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

Requires:       %{name}-libs = %{version}-%{release}
Conflicts:      toybox < 0.8.2-2
Provides:       libbz2.so.1()(64bit)

%description
bzip2 is a freely available, high-quality data compressor based on the
Burrows–Wheeler transform and Huffman coding. It provides command-line tools
to compress and decompress files (bzip2, bunzip2, and bzcat).

%description -l ru
bzip2 — свободно распространяемый высококачественный архиватор, основанный на
преобразовании Бёрроуза–Уилера и кодировании Хаффмана. Он предоставляет утилиты
командной строки для сжатия и распаковки файлов (bzip2, bunzip2 и bzcat).

%package devel
Summary:        Development files for %{name}
Summary(ru):    Файлы разработки для %{name}
Requires:       %{name} = %{version}-%{release}

%description -n %{name}-devel
This package contains header files and symlinks needed to develop applications
that use libbz2.

%description -l ru -n %{name}-devel
Этот подпакет содержит заголовочные файлы и символьные ссылки, необходимые для
разработки приложений, использующих libbz2.

%package libs
Summary:        Shared libraries for %{name}
Summary(ru):    Разделяемые библиотеки для %{name}

%description -n %{name}-libs
This package contains the shared library (libbz2) required by applications that
use bzip2 compression.

%description -l ru -n %{name}-libs
Этот подпакет содержит разделяемую библиотеку (libbz2), необходимую приложениям,
использующим сжатие bzip2.

%if %{with 32bit}
%package_32bit
%endif

%prep
%autosetup -p1
sed -i 's@\(ln -s -f \)$(PREFIX)/bin/@\1@' Makefile
sed -i 's@(PREFIX)/man@(PREFIX)/share/man@g' Makefile

%build
if [ %{_host} != %{_build} ]; then
  MFLAGS="CC=%{_arch}-unknown-linux-gnu-gcc AR=%{_arch}-unknown-linux-gnu-ar RANLIB=%{_arch}-unknown-linux-gnu-ranlib"
  sed -i 's/all: libbz2.a bzip2 bzip2recover test/all: libbz2.a bzip2 bzip2recover/' Makefile
else
  MFLAGS=
fi

sed -i 's@\(ln -s -f \)$(PREFIX)/bin/@\1@' Makefile
sed -i 's@(PREFIX)/man@(PREFIX)/share/man@g' Makefile

# RU: Стандартная 64-битная сборка в подкаталоге build64.
# EN: Standard 64-bit build in the build64 subdirectory.
mkdir -p build64
mkdir -p build32
tar -cf - --exclude=./build64 --exclude=./build32 . | (cd build64 && tar -xf -)
tar -cf - --exclude=./build64 --exclude=./build32 . | (cd build32 && tar -xf -)

pushd build64
make -f Makefile-libbz2_so
make clean
make
popd

%if %{with 32bit}
# RU: Стандартная 32-битная сборка в подкаталоге build32.
# EN: Standard 32-bit build in the build32 subdirectory.
pushd build32
sed -e 's/^CC=.*/CC=gcc -m32/' -i Makefile{,-libbz2_so}
make -f Makefile-libbz2_so
make libbz2.a
popd
%endif

%install
# RU: Установка 64-битной версии из build64.
# EN: Install 64-bit build from build64.
pushd build64
make PREFIX=%{buildroot}%{_prefix} install
cp -av libbz2.so.* %{buildroot}/usr/lib
ln -sv libbz2.so.%{version} %{buildroot}/usr/lib/libbz2.so
cp -v bzip2-shared %{buildroot}%{_bindir}/bzip2
for i in %{_bindir}/bzcat %{_bindir}/bunzip2; do
  ln -sfv bzip2 %{buildroot}$i
done
rm -f %{buildroot}/usr/lib/libbz2.a

find %{buildroot}/usr/lib -type f -name '*.so.*' -print -exec chmod -v 755 {} +
sleep 1
for lib in $(find %{buildroot}/usr/lib -type f -name '*.so.*'); do
  if file "$lib" | grep -q 'ELF 32-bit'; then
    echo "ERROR: !!!Found a 32-bit library in /usr/lib: $lib" >&2
    file "$lib" >&2
    exit 1
  fi
done
popd

%if %{with 32bit}
# RU: Установка 32-битной версии из build32.
# EN: Install 32-bit build from build32.
pushd build32
install -Dm755 libbz2.so.1.0.8 %{buildroot}/usr/lib32/libbz2.so.1.0.8
ln -sf libbz2.so.1.0.8 %{buildroot}/usr/lib32/libbz2.so
ln -sf libbz2.so.1.0.8 %{buildroot}/usr/lib32/libbz2.so.1
ln -sf libbz2.so.1.0.8 %{buildroot}/usr/lib32/libbz2.so.1.0
install -Dm644 libbz2.a %{buildroot}/usr/lib32/libbz2.a

find %{buildroot}/usr/lib32 -type f -name '*.so.*' -print -exec chmod -v 755 {} +
sleep 1
for lib in $(find %{buildroot}/usr/lib32 -type f -name '*.so.*'); do
  if file "$lib" | grep -q 'ELF 64-bit'; then
    echo "ERROR: !!!Found a 64-bit library in /usr/lib32: $lib" >&2
    file "$lib" >&2
    exit 1
  fi
done
popd
%endif

%check
make %{?_smp_mflags} check

%post -n %{name}-libs -p /sbin/ldconfig
%postun -n %{name}-libs -p /sbin/ldconfig

%files
%defattr(-,root,root)
%{_bindir}/*
%{_mandir}/man1/*

%files devel
%defattr(-,root,root)
%{_includedir}/bzlib.h
%{_libdir}/libbz2.so
%{_docdir}/*

%files libs
%defattr(-,root,root)
%{_libdir}/libbz2.so.*

%if %{with 32bit}
%files_32bit
%endif

%changelog
* Tue Jan 07 2025 NiceOS Team <niceos@ncsgp.ru> - 1.0.8-1
- Initial build for NICE OS
- Первая сборка для НАЙС.ОС
